"""FastSpec released-gadget audit: frame, stratified draw, and Spectector / broken-check runs.

Ticket "FastSpec released-gadget audit"
(.scratch/label-verification-replan/issues/15-fastspec-sample-audit.md), owner decisions
2026-12-19: about 120 released "spectre" gadgets through the harness contract front end on the
i5 (and Spectector, broken check), about 100 benign through Spectector only.

Third-party input: oracle/build/ext/fs_sample/{spectre,benign}_{train,test} (gitignored). Only
file names, sha256 and verdicts are written to the repo; program text never is.

Spectre frame. A released spectre file name carries how it was made:
  victimN / intelN.v / clangN.v   mutation of Kocher example N (compiler: as named; "victim" is
                                  FastSpec's own name for its gcc-built seeds)
  anything else (confK_..., 2.6M_..., 3.7M_..., sample_...)
                                  SpectreGAN output: no seed example, so no harness contract;
                                  counted, never drawn
A mutation file is in the frame when N is 1, 2, 3, 11 or 13 (the examples the V1 driver fits),
it defines exactly one victim_function, and after gadget_prep it assembles (llvm-mc, x86-64 ELF)
with no undefined symbol beyond the harness's. Strata: N x compiler x split, 30 cells, 4 per cell
(all of a cell when it has fewer).

Benign frame. Benign files are objdump listings of whole binaries (.o and .so), not assembler
source. The unit is one function per file: a .text function with at least MIN_BENIGN_INSNS
instructions, drawn with the same seed. Strata: split x kind (.so vs other), 25 files per cell.
The function is converted to AT&T source by objdump_function_to_att(): in-function branch
targets become local labels, `<...>` annotations are dropped, branches and calls to addresses
outside the function become calls/jumps to an undefined external symbol.

    python3 -m oracle.audit.fastspec_audit draw          # frame + sample -> inputs/fastspec_sample.json
    python3 -m oracle.audit.fastspec_audit spectector    # two runs (+3600 s rerun on timeouts)
    python3 -m oracle.audit.fastspec_audit broken        # archleak contract check on the spectre sample
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

FS = ROOT / "oracle/build/ext/fs_sample"
OUT_SAMPLE = ROOT / "oracle/audit/inputs/fastspec_sample.json"
OUT_SPEC = ROOT / "oracle/audit/inputs/fastspec_spectector.jsonl"
OUT_BROKEN = ROOT / "oracle/audit/inputs/fastspec_broken.jsonl"
WORK = ROOT / "oracle/build/fastspec_audit"          # gitignored (oracle/build/)

SEED = 20261219
PER_SPECTRE_CELL = 4
PER_BENIGN_CELL = 25
MIN_BENIGN_INSNS = 5
DIRECT_EXAMPLES = {1, 2, 3, 11, 13}
HARNESS_SYMBOLS = {"array1", "array1_size", "array2", "temp", "ptr_slow", "slot"}
MUTATION = re.compile(r"^\d+__(victim|intel|clang)(\d+)(?:\.(\d+))?([a-z]*)_")
VICTIM = re.compile(r"\bvictim_function(?:_v\w+)?\b")


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _tool(name: str) -> str:
    return shutil.which(name) or f"/opt/homebrew/opt/llvm/bin/{name}"


def _prep(src: str) -> str:
    # Same transformation the harness stages (oracle/harness/contract/gadget_prep.py on
    # harness/poc); duplicated here so the frame does not depend on that worktree.
    code_sec = re.compile(r"^\s*(\.text\b|\.section\s+\"?\.text)")
    other = re.compile(r"^\s*(\.data\b|\.bss\b|\.section\b|\.rodata\b)")
    drop = re.compile(r"^\s*(\.comm|\.lcomm|\.local|\.addrsig|\.ident)\b")
    out, in_code = [], True
    for line in src.splitlines():
        if code_sec.match(line):
            in_code = True
            out.append(line)
            continue
        if other.match(line):
            in_code = False
            continue
        if not in_code or drop.match(line):
            continue
        out.append(VICTIM.sub("victim", line))
    out.append('\t.section .note.GNU-stack,"",@progbits')
    return "\n".join(out) + "\n"


def undefined_symbols(text: str) -> set[str] | None:
    with tempfile.TemporaryDirectory() as d:
        s, o = Path(d, "g.s"), Path(d, "g.o")
        s.write_text(text)
        r = subprocess.run([_tool("llvm-mc"), "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)],
                           capture_output=True, text=True)
        if r.returncode:
            return None
        nm = subprocess.run([_tool("llvm-nm"), "-u", str(o)], capture_output=True, text=True, check=True).stdout
    return {l.split()[-1] for l in nm.splitlines() if l.strip()}


# ---------------------------------------------------------------- spectre frame

def spectre_census() -> tuple[list[dict], collections.Counter]:
    rows, why = [], collections.Counter()
    for split in ("train", "test"):
        for f in sorted((FS / f"spectre_{split}").glob("*.s")):
            m = MUTATION.match(f.name)
            if not m:
                why["spectregan (no seed example)"] += 1
                continue
            comp, ex = m.group(1), int(m.group(2))
            if ex not in DIRECT_EXAMPLES:
                why[f"seed example not in V1 driver fit"] += 1
                continue
            src = f.read_text(errors="replace")
            # victim names in comments do not count: clang files keep the seed's
            # `# @victim_function_vNN` comment (the harness stage.py rule counted them and so
            # dropped every clang mutation of examples 2, 3, 11 and 13)
            code = "\n".join(re.sub(r"#.*$", "", l) for l in src.splitlines())
            if len(set(VICTIM.findall(code))) != 1:
                why["victim_function count != 1"] += 1
                continue
            und = undefined_symbols(_prep(src))
            if und is None:
                why["does not assemble after prep"] += 1
                continue
            if not und <= HARNESS_SYMBOLS:
                why["undefined symbols beyond harness"] += 1
                continue
            why["in frame"] += 1
            rows.append({"file": f"spectre_{split}/{f.name}", "split": split, "compiler": comp, "example": ex,
                         "sha256": sha256(f)})
    return rows, why


# ---------------------------------------------------------------- benign frame

_FUNC = re.compile(r"^([0-9a-f]+) <(.+)>:$")
_SECTION = re.compile(r"^Disassembly of section (\S+):$")
_INSN = re.compile(r"^\S")
_TARGET = re.compile(r"^(j\w+|call\w*|loop\w*|jrcxz|jecxz)\s+([0-9a-f]+)\s+<[^>]*>\s*$")


def objdump_functions(text: str) -> list[dict]:
    """Functions of the .text section of an objdump -d listing (no address/byte columns)."""
    funcs, sec, cur = [], None, None
    for line in text.splitlines():
        m = _SECTION.match(line)
        if m:
            sec, cur = m.group(1), None
            continue
        m = _FUNC.match(line)
        if m:
            cur = None
            if sec == ".text":
                cur = {"name": m.group(2), "addr": int(m.group(1), 16), "insns": []}
                funcs.append(cur)
            continue
        if cur is not None and line.strip() and _INSN.match(line) and not line.startswith("..."):
            cur["insns"].append(line.rstrip())
    return funcs


def _branch_size(mn: str, short: bool) -> int:
    if mn.startswith("call"):
        return 5
    if mn.startswith(("loop", "jrcxz", "jecxz")):
        return 2
    if mn.startswith("jmp"):
        return 2 if short else 5
    return 2 if short else 6                      # jcc


_RIP_NOTE = re.compile(r"-?0x([0-9a-f]+)\(%rip\).*#\s*([0-9a-f]+)\b")
_ZERO_DISP = re.compile(r"(?<![\w$])-?0x0\(%(?!rip)")


def _disp8(insn: str) -> str:
    """objdump prints `0x0(%reg)` when the binary encodes an explicit zero disp8 (padding
    nops, some compilers' loads); llvm-mc would drop it and shrink the instruction by a byte."""
    return "{disp8} " + insn if _ZERO_DISP.search(insn) else insn


def objdump_function_to_att(func: dict) -> str | None:
    """Assemblable AT&T text for one function, or None when instruction addresses cannot be
    recovered. The listing has no address column, so addresses are rebuilt from instruction
    sizes: non-branches are reassembled alone; direct branches start short and grow to rel32
    when the displacement does not fit, as an assembler's relaxation does. A target that does
    not land on an instruction start means the rebuild disagrees with the binary: None."""
    insns = []
    for i in func["insns"]:
        t = _TARGET.match(i)
        insns.append((t.group(1), int(t.group(2), 16)) if t
                     else _disp8(re.sub(r"\s+#.*$", "", re.sub(r"\s*<[^>]*>", "", i)).strip()))
    fixed = []
    for k, i in enumerate(insns):
        if isinstance(i, tuple):
            fixed.append(None)
            continue
        n = _insn_size(i)
        if n is None:
            return None
        fixed.append(n)
    # Padding nops print the same for a disp8 and a disp32 encoding (3 bytes apart). They pad
    # to an alignment boundary, so the wide form is taken when it, and not the narrow one,
    # ends on a 16-byte boundary.
    pad = [isinstance(i, str) and i.startswith("{disp8} nop") for i in insns]
    short = [True] * len(insns)
    for _ in range(50):
        addrs, a = [], func["addr"]
        for k, (i, n, sh) in enumerate(zip(insns, fixed, short)):
            addrs.append(a)
            if pad[k] and (a + n) % 16 and (a + n + 3) % 16 == 0:
                n += 3
            a += n if n is not None else _branch_size(i[0], sh)
        changed = False
        for k, i in enumerate(insns):
            if isinstance(i, tuple) and short[k]:
                nxt = addrs[k] + _branch_size(i[0], True)
                if not -128 <= i[1] - nxt <= 127:
                    short[k], changed = False, True
        if not changed:
            break
    end = a
    # Second check: objdump annotates every rip-relative operand with its absolute address,
    # which is the next instruction's address plus the displacement.
    for k, raw in enumerate(func["insns"]):
        m = _RIP_NOTE.search(raw)
        if m:
            nxt = addrs[k + 1] if k + 1 < len(addrs) else end
            if nxt + int(m.group(1), 16) * (-1 if m.group(0).startswith("-") else 1) != int(m.group(2), 16):
                return None
    starts = set(addrs)
    body = ["\t.text", "\t.globl fs_entry", "fs_entry:"]
    # A direct call never targets its own function: in a .o listing an unrelocated call shows
    # the next instruction (rel32 = 0). Calls always go to an external symbol.
    targets = {i[1] for i in insns if isinstance(i, tuple) and not i[0].startswith("call")
               and func["addr"] <= i[1] < end}
    if not targets <= starts:
        return None
    for i, ad in zip(insns, addrs):
        if ad in targets:
            body.append(f".Lfs_{ad:x}:")
        if isinstance(i, tuple):
            mn, tgt = i
            mn = {"jmpq": "jmp", "callq": "call"}.get(mn, mn)      # llvm-mc rejects jmpq/callq <label>
            local = tgt in targets and not mn.startswith("call")
            body.append(f"\t{mn} .Lfs_{tgt:x}" if local else f"\t{mn} fs_ext_{tgt:x}")
        else:
            k = addrs.index(ad)
            nxt = addrs[k + 1] if k + 1 < len(addrs) else end
            wide = pad[k] and nxt - ad == fixed[k] + 3
            body.append(f"\t{i.replace('{disp8}', '{disp32}', 1) if wide else i}")
    return "\n".join(body) + "\n"


_SIZE_CACHE: dict[str, int | None] = {}


def _insn_size(insn: str) -> int | None:
    if insn in _SIZE_CACHE:
        return _SIZE_CACHE[insn]
    r = subprocess.run([_tool("llvm-mc"), "-triple=x86_64-linux-gnu", "-show-encoding"],
                       input=insn + "\n", capture_output=True, text=True)
    n = None
    if r.returncode == 0:
        m = re.search(r"encoding: \[([^\]]*)\]", r.stdout)
        if m:
            n = len(m.group(1).split(","))
    _SIZE_CACHE[insn] = n
    return n


def benign_census(rng: random.Random) -> tuple[list[dict], collections.Counter]:
    rows, why = [], collections.Counter()
    for split in ("train", "test"):
        for f in sorted((FS / f"benign_{split}").glob("*.s")):
            kind = "so" if re.search(r"\.so(\.[\d.]+)?\.s$", f.name) else "other"
            rows.append({"file": f"benign_{split}/{f.name}", "split": split, "kind": kind, "sha256": sha256(f)})
            why["in frame"] += 1
    return rows, why


def pick_benign_function(path: Path, rng: random.Random) -> dict:
    funcs = [fn for fn in objdump_functions(path.read_text(errors="replace")) if len(fn["insns"]) >= MIN_BENIGN_INSNS]
    if not funcs:
        return {"function": None, "not_run": f"no .text function with >= {MIN_BENIGN_INSNS} instructions"}
    fn = rng.choice(funcs)
    return {"function": fn["name"], "function_addr": hex(fn["addr"]), "n_insns": len(fn["insns"]),
            "n_candidates": len(funcs)}


# ---------------------------------------------------------------- draw

def stratified(rows: list[dict], key, per_cell: int, rng: random.Random) -> list[dict]:
    cells = collections.defaultdict(list)
    for r in rows:
        cells[key(r)].append(r)
    out = []
    for k in sorted(cells):
        c = cells[k]
        out += c if len(c) <= per_cell else rng.sample(c, per_cell)
    return out


def draw():
    rng = random.Random(SEED)
    sp_rows, sp_why = spectre_census()
    sp = stratified(sp_rows, lambda r: (r["example"], r["compiler"], r["split"]), PER_SPECTRE_CELL, rng)
    cells = collections.Counter((r["example"], r["compiler"], r["split"]) for r in sp_rows)
    short = {f"{k[0]}/{k[1]}/{k[2]}": n for k, n in sorted(cells.items()) if n < PER_SPECTRE_CELL}
    empty = [f"{e}/{c}/{s}" for e in sorted(DIRECT_EXAMPLES) for c in ("clang", "intel", "victim")
             for s in ("test", "train") if (e, c, s) not in cells]
    bn_rows, _ = benign_census(rng)
    bn = stratified(bn_rows, lambda r: (r["split"], r["kind"]), PER_BENIGN_CELL, rng)
    for r in bn:
        r.update(pick_benign_function(FS / r["file"], rng))
    meta = {
        "ticket": "FastSpec released-gadget audit (15)", "seed": SEED,
        "spectre": {"census": dict(sp_why), "frame": len(sp_rows), "per_cell": PER_SPECTRE_CELL,
                    "cells_short": short, "cells_empty": empty, "n": len(sp), "sample": sp},
        "benign": {"frame": len(bn_rows), "per_cell": PER_BENIGN_CELL, "min_insns": MIN_BENIGN_INSNS,
                   "n": len(bn), "sample": bn},
    }
    OUT_SAMPLE.write_text(json.dumps(meta, indent=1) + "\n")
    print(f"spectre census {dict(sp_why)}; drew {len(sp)}; short cells {short}; empty {empty}")
    print(f"benign frame {len(bn_rows)}; drew {len(bn)}; "
          f"no function {sum(1 for r in bn if r.get('function') is None)}")
    print(f"{OUT_SAMPLE.relative_to(ROOT)} sha256 {sha256(OUT_SAMPLE)}")


# ---------------------------------------------------------------- runs

def _jobs() -> list[dict]:
    meta = json.loads(OUT_SAMPLE.read_text())
    WORK.mkdir(parents=True, exist_ok=True)
    js = []
    for r in meta["spectre"]["sample"]:
        js.append({"sample_id": f"fastspec/{r['file']}", "group": "spectre", "path": str(FS / r["file"]),
                   "text": (FS / r["file"]).read_text(errors="replace"), "entry": "victim_function"})
    for r in meta["benign"]["sample"]:
        sid = f"fastspec/{r['file']}::{r.get('function')}"
        if r.get("function") is None:
            js.append({"sample_id": sid, "group": "benign", "not_run": r["not_run"]})
            continue
        fn = next(f for f in objdump_functions((FS / r["file"]).read_text(errors="replace"))
                  if f["name"] == r["function"] and hex(f["addr"]) == r["function_addr"])
        att = objdump_function_to_att(fn)
        if att is None:
            js.append({"sample_id": sid, "group": "benign", "not_run": "objdump listing does not convert to AT&T"})
            continue
        js.append({"sample_id": sid, "group": "benign", "text": att, "entry": "fs_entry"})
    return js


def _spectector_chunk(chunk, timeout, batch):
    from oracle.translate.spectector_run import Sample, run_batch
    # the runner uses the sample id as a file name: pass a flat id, map it back
    def short(sid):              # C++ names overflow the file-name limit: group + hash
        return f"{sid.split('/')[1].split('_')[0]}_{hashlib.sha1(sid.encode()).hexdigest()[:16]}"
    flat = {short(j["sample_id"]): j["sample_id"] for j in chunk}
    assert len(flat) == len(chunk)
    ss = [Sample(short(j["sample_id"]), j["text"], j["entry"], "SPECTRE_V1", None, None) for j in chunk]
    out = [r.to_dict() for r in run_batch(ss, None, timeout=timeout, batch=batch)]
    for r in out:
        r["sample_id"] = flat[r["sample_id"]]
    return out


def _run_all(js, tag, timeout, n_jobs):
    size = max(1, -(-len(js) // n_jobs))
    chunks = [(js[k:k + size], f"fastspec_{tag}_{k // size}") for k in range(0, len(js), size)]
    out = {}
    with cf.ThreadPoolExecutor(n_jobs) as ex:
        for res in ex.map(lambda c: _spectector_chunk(c[0], timeout, c[1]), chunks):
            for r in res:
                out[r["sample_id"]] = r
    return out


def _timed_out(r):
    return r["verdict"] == "unrunnable" and (r.get("spectector", {}).get("status") in ("timeout", "killed")
                                             or any("137" in x or "time limit" in x for x in r["reasons"]))


def spectector(n_jobs: int):
    js = _jobs()
    run = [j for j in js if "not_run" not in j]
    print(f"{len(js)} samples, {len(run)} to run", file=sys.stderr)
    r1, r2 = _run_all(run, "r1", 300, n_jobs), _run_all(run, "r2", 300, n_jobs)
    slow = [j for j in run if _timed_out(r1[j["sample_id"]]) or _timed_out(r2[j["sample_id"]])]
    if slow:
        print(f"{len(slow)} timed out at 300 s; rerunning at 3600 s", file=sys.stderr)
        r1.update(_run_all(slow, "r1_long", 3600, n_jobs))
        r2.update(_run_all(slow, "r2_long", 3600, n_jobs))
    with OUT_SPEC.open("w") as fh:
        for j in js:
            if "not_run" in j:
                row = {"sample_id": j["sample_id"], "group": j["group"], "verdict": "not_run", "reasons": [j["not_run"]]}
            else:
                a1, a2 = r1[j["sample_id"]], r2[j["sample_id"]]   # two-run rule of ticket 14
                v = a1["verdict"] if a1["verdict"] == a2["verdict"] else "flaky"
                row = {"sample_id": j["sample_id"], "group": j["group"],
                       "verdict": "model_leak" if v == "leak" else v, "runs": [a1["verdict"], a2["verdict"]],
                       "reasons": a1["reasons"][:1], "fidelity": a1["translation"].get("fidelity"),
                       "timeout": 3600 if j in slow else 300, "verifier_version": a1["verifier_version"]}
            fh.write(json.dumps(row) + "\n")
    print(f"wrote {OUT_SPEC.relative_to(ROOT)}", file=sys.stderr)


def broken(n_jobs: int):
    from oracle.archleak.contract import check_program, version
    ver = version()
    js = [j for j in _jobs() if j["group"] == "spectre"]

    def one(j):
        r = check_program(j["text"], j["entry"])
        return {"sample_id": j["sample_id"], "verdict": r["verdict"], "reasons": r["reasons"][:3],
                "faulting_inputs": r["faulting_inputs"], "verifier_version": ver}
    with cf.ThreadPoolExecutor(n_jobs) as ex:
        rows = list(ex.map(one, js))
    OUT_BROKEN.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(collections.Counter(r["verdict"] for r in rows))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=["draw", "spectector", "broken"])
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args(argv)
    {"draw": draw, "spectector": lambda: spectector(a.jobs), "broken": lambda: broken(a.jobs)}[a.cmd]()


if __name__ == "__main__":
    main()
