#!/usr/bin/env python3
"""Real compiled x86-64 functions as whole, runnable victims.

extract  : every function of a package's gcc `-S` output that can run on its own: no indirect jumps,
           no segment-relative code, no fences, at least one conditional branch and two memory
           operands. Text is kept as compiled, labels included. Three edits only, all recorded:
           a jump out of the function (tail call, kernel return thunk) becomes a jump to a `ret`,
           a call becomes a call to a stub that returns 0 (`calls` counts them), and debug and CFI
           directives are dropped.
assemble : many functions in one assembler run, each cut out as flat bytes for the lift's world.
           External symbols are pinned to world cells.

    python3 -m oracle.harness.func.corpus --debian ~/specexec_realworld/debian_asm --out <functions.jsonl>
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path

from oracle.archleak import tainted as T
from realworld.asm import extract_named_functions

VERSION = "func-corpus@1"
MAX_INSNS = 200
SYM_BASE, SYM_STEP = T.DATA + 0x1000, 0x100          # external symbols: 0x301000 .. 0x30ffff

_LABEL = re.compile(r"^\s*(\.?[A-Za-z_][\w.$]*|\d+):")
_JUMP = re.compile(r"^\s*(?:notrack\s+)?(j[a-z]+)\s+(\S+)$")
_REJECT = [
    (re.compile(r"^\s*(?:notrack\s+)?j[a-z]+q?\s+\*"), "indirect jump"),
    (re.compile(r"%[fg]s:"), "segment-relative"),
    (re.compile(r"^\s*(syscall|sysenter|int\b|int3|ud2|hlt|cpuid|rdtscp?|rdpmc|rdmsr|wrmsr|[lms]fence|clflush\w*|"
                r"x(begin|end|abort|getbv|save\w*|rstor\w*)|in[bwl]|out[bwl]|cli|sti|swapgs|std)\b"), "system or fence"),
    (re.compile(r"%[xyz]mm|%st|%mm\d|^\s*f[a-z]+\b"), "vector or x87"),       # not modelled by the lift's def-use
    (re.compile(r"^\s*(rep|repz|repe|repnz|repne|lods|stos|movs[bwlq]$|scas|cmps)"), "string instruction"),
]


_PRODUCER = re.compile(r'\.(?:string|ascii)\s+"(GNU C[^"]*)')


def clean(lines: list[str]) -> list[str]:
    """Code and code labels only."""
    out = []
    for raw in lines:
        for part in raw.split(";"):
            s = part.split("#", 1)[0].rstrip()
            if not s.strip():
                continue
            t = s.strip()
            if _LABEL.match(t):
                name, rest = t.split(":", 1)
                if not re.match(r"\.L(VL|FB|FE|BB|BE|VU|SFI|FSB|LSDA)", name):
                    out.append(name + ":")
                if rest.strip():
                    out.append("\t" + rest.strip())
            elif not t.startswith("."):
                out.append("\t" + t)
    return out


def victim(lines: list[str], name: str) -> tuple[list[str] | None, str | list[str]]:
    """(runnable text, edits) or (None, reason)."""
    body = clean(lines)
    labels = {l[:-1] for l in body if l.endswith(":")}
    out, edits = [], []
    for l in body:
        if l.endswith(":"):
            out.append(l)
            continue
        for rx, why in _REJECT:
            if rx.search(l):
                return None, why
        if re.match(r"\s*(notrack\s+)?callq?\b", l):
            edits.append(l.strip())
            l = "\tcall\t.Lout_call"
        m = _JUMP.match(l)
        if m and m.group(2) not in labels and not re.fullmatch(r"\d+[bf]", m.group(2)):
            edits.append(l.strip())
            l = f"\t{m.group(1)}\t.Lout_ret"
        out.append(l)
    ins = [l for l in out if not l.endswith(":")]
    if len(ins) > MAX_INSNS:
        return None, "too long"
    if not any(_JUMP.match(l) and not l.split()[0].startswith("jmp") for l in ins):
        return None, "no conditional branch"
    if sum("(" in l and not l.split()[0].startswith(("lea", "nop")) for l in ins) < 2:
        return None, "fewer than two memory operands"
    tail = [".Lout_call:", "\txorl\t%eax, %eax", "\tret"] if any(".Lout_call" in l for l in ins) else []
    return out + [".Lout_ret:", "\tret"] + tail, edits


_EXT = re.compile(r"(?<![%\w.])(\.?[A-Za-z_][\w.$]*(?:@\w+)?)")


def _pin(lines: list[str], i: int) -> tuple[list[str], dict[str, str]]:
    """Unique local labels, absolute external symbols."""
    labels = {l[:-1] for l in lines if l.endswith(":")}
    ext: dict[str, str] = {}

    def fix(m):
        s = m.group(1)
        if s in labels:
            return f".Lf{i}_{s.strip('.')}"
        base = s.split("@")[0]
        return ext.setdefault(base, f"Xf{i}_{len(ext)}")

    out = []
    for l in lines:
        if l.endswith(":"):
            out.append(f".Lf{i}_{l[:-1].strip('.')}:" if not l[:-1].isdigit() else l)
            continue
        op, _, rest = l.strip().partition("\t")
        if not rest:
            op, _, rest = l.strip().partition(" ")
        if not re.fullmatch(r"\d+[bf]", rest):
            rest = _EXT.sub(fix, rest)
        out.append(f"\t{op}\t{rest.replace('(%rip)', '')}")
    return out, ext


def assemble(funcs: list[list[str]], base: int = 0) -> list[tuple[bytes, dict[str, int]] | None]:
    """[(flat bytes, {external symbol: address})] per function; None = does not assemble."""
    if not funcs:
        return []
    out, syms = [".text"], []
    for i, f in enumerate(funcs):
        ls, ext = _pin(f, i)
        addr = {s: SYM_BASE + SYM_STEP * k for k, s in enumerate(ext)}
        syms.append(addr)
        out += [f".set {x}, {addr[s]:#x}" for s, x in ext.items()] + [f"func{i}:"] + ls
    out += [f"func{len(funcs)}:"]
    with tempfile.TemporaryDirectory() as d:
        s, o, b = Path(d, "g.s"), Path(d, "g.o"), Path(d, "g.bin")
        s.write_text("\n".join(out) + "\n")
        r = subprocess.run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)],
                           capture_output=True, text=True)
        bad = r.returncode
        if not bad:
            bad = "R_X86_64" in subprocess.run([f"{T.LLVM}/llvm-readobj", "-r", str(o)], capture_output=True,
                                               text=True).stdout or T.apx_instructions(o)
        if bad:
            if len(funcs) == 1:
                return [None]
            h = len(funcs) // 2
            return assemble(funcs[:h]) + assemble(funcs[h:])
        nm = subprocess.run([f"{T.LLVM}/llvm-nm", str(o)], capture_output=True, text=True, check=True).stdout
        off = {l.split()[2]: int(l.split()[0], 16) for l in nm.splitlines() if re.search(r" func\d+$", l)}
        subprocess.run([f"{T.LLVM}/llvm-objcopy", "-O", "binary", "--only-section=.text", str(o), str(b)], check=True)
        blob = b.read_bytes()
    return [(blob[off[f"func{i}"]:off[f"func{i + 1}"]], syms[i]) for i in range(len(funcs))]


def _file(args):
    path, pkg, opt = args
    rows, why = [], collections.Counter()
    src = Path(path).read_text(errors="replace")
    fs = extract_named_functions(src)
    # the compiler's own record of its flags: the last -O wins (sqlite3's "-O0" build is `-O0 -O2`)
    m = _PRODUCER.search(src)
    flags = m.group(1) if m else ""
    opts = re.findall(r"(?<!\S)-O\w*", flags)
    opt = opts[-1] if opts else opt + "?"
    for name, lines in fs.items():
        v, info = victim(lines, name)
        why["kept" if v else info] += 1
        if v:
            rows.append({"package": pkg, "file": Path(path).name, "function": name, "compiler": flags.split(" -")[0] or "gcc",
                         "opt": opt, "flags": flags,
                         "text": v, "edits": info, "calls": sum(".Lout_call" in l and ":" not in l for l in v),
                         "text_sha1": hashlib.sha1("\n".join(v).encode()).hexdigest()})
    return rows, why


def main(argv=None):
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--debian", type=Path)
    g.add_argument("--linux", type=Path, help="realworld.rebuild_linux_asm output (before/after patch functions)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    if a.linux:
        why = collections.Counter()
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with open(a.out, "w") as f:
            for r in map(json.loads, open(a.linux)):
                v, info = victim(r["text"], r["function"])
                why[r["side"], "kept" if v else info] += 1
                if v:
                    f.write(json.dumps({**r, "text": v, "edits": info,
                                        "calls": sum(".Lout_call" in l and ":" not in l for l in v),
                                        "text_sha1": hashlib.sha1("\n".join(v).encode()).hexdigest()}) + "\n")
        print(*(f"{v:5d}  {k}" for k, v in sorted(why.items())), sep="\n")
        return
    jobs = []
    for d in sorted(a.debian.expanduser().iterdir()):
        m = re.match(r"(.+)-amd64-gcc(-O0-hoff)?$", d.name)
        if m:
            jobs += [(str(p), m.group(1), "-O0" if m.group(2) else "-O2") for p in sorted(d.rglob("*.s"))
                     if "conftest" not in p.name]
    why, seen, n = collections.Counter(), set(), 0
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(a.workers) as ex, open(a.out, "w") as f:
        for rows, w in ex.map(_file, jobs, chunksize=8):
            why.update(w)
            for r in rows:
                if r["text_sha1"] in seen:              # the same function built twice (static and shared)
                    why["duplicate text"] += 1
                    continue
                seen.add(r["text_sha1"])
                f.write(json.dumps({"id": f"{r['package']}:{r['function']}:{r['opt']}:{r['text_sha1'][:8]}", **r}) + "\n")
                n += 1
    print(f"{len(jobs)} files; {n} functions written")
    for k, v in why.most_common():
        print(f"  {v:6d}  {k}")


if __name__ == "__main__":
    main()
