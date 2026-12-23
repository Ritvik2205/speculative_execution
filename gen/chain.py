"""Leak chain of a PHT template body: the instructions that carry the attacker's address to the transmit.

canonical_core (gen/minimality_gate.py) keys on every instruction of a body, dead ones included,
so two bodies that leak through the same two loads count as two cores. This traces the body on the
template's mispredicted side in the lift's emulator, builds def-use edges over registers, flags and
memory (memory edges come from the addresses actually touched), and keeps the instructions that are
both derived from the attacker register and needed by the transmit's address.

    python3 gen/chain.py bodies.jsonl [--out chains.jsonl]      # rows with gated_body + lift
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import capstone  # noqa: E402
from capstone import x86_const as X  # noqa: E402

from gen.synth.spectector_gadgets import render_spec_gate_tainted  # noqa: E402
from oracle.archleak import tainted as T  # noqa: E402
from oracle.harness.pointer import fast_trace, lift as PL  # noqa: E402
from oracle.harness.pointer.lift_revizor import compile_template  # noqa: E402

VERSION = "leak-chain@1"

FAMILY: dict[str, str] = {}
for _b, _s in {"rax": "eax ax al ah", "rbx": "ebx bx bl bh", "rcx": "ecx cx cl ch", "rdx": "edx dx dl dh",
               "rsi": "esi si sil", "rdi": "edi di dil", "rbp": "ebp bp bpl", "rsp": "esp sp spl"}.items():
    for _r in [_b, *_s.split()]:
        FAMILY[_r] = _b
for _i in range(8, 16):
    for _r in (f"r{_i}", f"r{_i}d", f"r{_i}w", f"r{_i}b"):
        FAMILY[_r] = f"r{_i}"

_md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
_md.detail = True
_SUFFIX = re.compile(r"^(mov|lea|add|sub|xor|or|and|cmp|test|imul|neg|not|inc|dec|adc|sbb|sh[lr]|sa[lr]|ro[lr]|bt)[qlwb]$")
_PREFIX: dict[str, int] = {}


class ChainError(ValueError):
    """The body has no chain this module can state; the message says why."""


def is_instr(line: str) -> bool:
    s = line.strip()
    return bool(s) and not s.endswith(":") and not s.startswith((".", "#"))


def split_operands(s: str) -> list[str]:
    return [o.strip() for o in re.split(r",(?![^()]*\))", s) if o.strip()]


def build(body: list[str], attacker_reg: str, fenced: bool = False) -> bytes:
    asm, err = compile_template(render_spec_gate_tainted(body, attacker_reg=attacker_reg, fenced=fenced))
    if asm is None:
        raise ChainError(f"does not compile: {err}")
    code, err = T.assemble(asm)
    if code is None:
        raise ChainError(err)
    return code


_ASM = re.compile(r'^"(.*)\\n"\)?;?$')


def build_many(jobs: list[tuple[list[str], str]]) -> list[bytes | None]:
    """build() for many (body, attacker register) pairs in one assembler run; None = does not build.

    build() starts six programs per body. Here every gadget goes into one file under its own symbol
    and is cut out by symbol offset. The gadget holds no position-dependent bytes (sz and arr are
    absolute, branches are local), so the bytes equal build()'s; tests/gen/test_counterfactual.py
    checks that, and the stage step re-checks every program it writes."""
    if not jobs:
        return []
    out = [f".set sz, {T.SZ:#x}", f".set arr, {T.ARR:#x}", ".text"]
    for i, (body, reg) in enumerate(jobs):
        c = render_spec_gate_tainted(body, attacker_reg=reg)
        ls = [m.group(1) for l in c.splitlines() if (m := _ASM.match(l.strip()))]
        ls = ls[next(k for k, l in enumerate(ls) if l == "gadget:") + 1:]
        ls = [T._RIPSYM.sub(lambda m: m.group(0) if m.group(1).startswith(".L") else m.group(1), l) for l in ls]
        out += [f"gadget{i}:"] + [l.replace(".L", f".Lg{i}_") for l in ls]
    out += [f"gadget{len(jobs)}:"]
    with tempfile.TemporaryDirectory() as d:
        s, o, b = Path(d, "g.s"), Path(d, "g.o"), Path(d, "g.bin")
        s.write_text("\n".join(out) + "\n")
        r = subprocess.run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)],
                           capture_output=True, text=True)
        if r.returncode or T.apx_instructions(o):      # one bad body: halve until it is alone
            if len(jobs) == 1:
                return [None]
            h = len(jobs) // 2
            return build_many(jobs[:h]) + build_many(jobs[h:])
        nm = subprocess.run([f"{T.LLVM}/llvm-nm", str(o)], capture_output=True, text=True, check=True).stdout
        off = {l.split()[2]: int(l.split()[0], 16) for l in nm.splitlines() if l.split()[-1].startswith("gadget")}
        subprocess.run([f"{T.LLVM}/llvm-objcopy", "-O", "binary", "--only-section=.text", str(o), str(b)], check=True)
        blob = b.read_bytes()
    return [blob[off[f"gadget{i}"]:off[f"gadget{i + 1}"]] for i in range(len(jobs))]


def _prefix(attacker_reg: str) -> int:
    """Instructions executed on the in-bounds side before the body starts."""
    if attacker_reg not in _PREFIX:
        tr = PL._trace(build([], attacker_reg), 0, None, T.A1_SIZE)
        _PREFIX[attacker_reg] = sum(e[0] == "pc" for e in tr) - 4      # jmp; restore rbp, rsp; ret
    return _PREFIX[attacker_reg]


def analyse(body: list[str], lift: dict, attacker_reg: str = "r15", code: bytes | None = None) -> dict:
    """{chain, lines (body indices on the chain), access, transmit, address_regs: {line: [families]}}"""
    fast_trace.install()
    code = code or build(body, attacker_reg)
    x, mode = lift["x"], lift["mode"]
    v1, v2 = PL.PROBE[mode]
    tr = PL._trace(code, x, PL.window(mode, v1), PL.BIG_SZ, mode)
    ti, _ = PL.first_dependence(tr, PL._trace(code, x, PL.window(mode, v2), PL.BIG_SZ, mode))
    if ti is None:
        raise ChainError("no access depends on the plant")

    lines = [i for i, l in enumerate(body) if is_instr(l)]
    if any(body[i].strip() in ("lock", "rep", "repz", "repe", "repnz", "repne") for i in lines):
        raise ChainError("prefix on its own line (joins the next instruction)")
    pcs = [e[1] for e in tr if e[0] == "pc"]
    start = pcs[_prefix(attacker_reg)]
    insns = []
    for ins in _md.disasm(code[start - T.CODE:], start):
        insns.append(ins)
        if len(insns) == len(lines) + 1:
            break
    if len(insns) != len(lines) + 1 or insns.pop().mnemonic != "jmp":      # the template's jump past the other side
        raise ChainError("body does not decode one instruction per line")
    where = {ins.address: k for k, ins in enumerate(insns)}

    steps, cur, transmit = [], None, None            # executed body steps: [k, reads, writes]
    for j, e in enumerate(tr):
        if e[0] == "pc":
            cur = [where[e[1]], [], []] if e[1] in where else None
            if cur:
                steps.append(cur)
        elif cur is not None and e[0] in ("r", "w"):
            cur[1 if e[0] == "r" else 2].append((e[1], e[2]))
        if j == ti:
            if cur is None:
                raise ChainError("the transmit is outside the body")
            transmit = len(steps) - 1
            break

    last: dict = {attacker_reg: "A"}                  # register family / memory byte -> producing step
    nodes = []
    for n, (k, reads, writes) in enumerate(steps):
        ins = insns[k]
        rr, rw = ins.regs_access()
        name = lambda r: "flags" if r == X.X86_REG_EFLAGS else FAMILY.get(ins.reg_name(r))  # noqa: E731
        mem = [o.mem for o in ins.operands if o.type == X.X86_OP_MEM]
        addr = {name(r) for m in mem for r in (m.base, m.index) if r} - {None}
        zero = (ins.id in (X.X86_INS_XOR, X.X86_INS_SUB) and len(ins.operands) == 2
                and all(o.type == X.X86_OP_REG for o in ins.operands)
                and ins.operands[0].reg == ins.operands[1].reg)
        src = set() if zero else {name(r) for r in rr} - {None}
        for r in rw:                                   # 8/16-bit writes keep the rest of the register
            f = name(r)
            if f and f != "flags" and not ins.reg_name(r).endswith("d") and ins.reg_name(r) != f \
                    and not ins.reg_name(r).startswith("e"):
                src.add(f)
        frm = {r: last.get(r) for r in src | addr}
        memfrm = {last.get(("m", a + b)) for a, s in reads for b in range(s)} - {None}
        nodes.append({"k": k, "from": frm, "mem": memfrm, "addr": addr, "reads": reads})
        for r in rw:
            if name(r):
                last[name(r)] = n
        for a, s in writes:
            for b in range(s):
                last[("m", a + b)] = n

    tainted: set = set()
    for n, nd in enumerate(nodes):
        if (set(nd["from"].values()) | nd["mem"]) & (tainted | {"A"}):
            tainted.add(n)
    keep, todo = set(), [nodes[transmit]["from"].get(r) for r in nodes[transmit]["addr"]]
    while todo:
        p = todo.pop()
        if isinstance(p, int) and p in tainted and p not in keep:
            keep.add(p)
            todo += list(nodes[p]["from"].values()) + list(nodes[p]["mem"])
    chain = sorted(keep) + [transmit]
    access = next((n for n in chain[:-1] if any(a < PL.WINDOW_END and a + s > T.SECRET for a, s in nodes[n]["reads"])),
                  None)
    if access is None:
        raise ChainError("no chain instruction reads the planted window")

    num = {n: f"n{i}" for i, n in enumerate(chain)}
    label = lambda p: "A" if p == "A" else num.get(p, "p")  # noqa: E731

    def show(n):
        nd = nodes[n]
        op, _, rest = body[lines[nd["k"]]].strip().partition("\t")
        if not rest:
            op, _, rest = op.partition(" ")
        ops = split_operands(rest)
        name = lambda m: label(nd["from"].get(FAMILY.get(m.group(1), m.group(1))))  # noqa: E731
        mems = [re.sub(r"%(\w+)", name, o) for o in ops if "(" in o]
        if n == transmit:
            return "T " + mems[0]
        out = []
        for i, o in enumerate(ops):
            if "(" in o:
                spilled = sorted(num[p] for p in nd["mem"] if p in num)
                out.append(re.sub(r"%(\w+)", name, o) + ("=" + "+".join(spilled) if spilled else ""))
            elif o.startswith("%"):
                f = FAMILY.get(o[1:])
                if i < len(ops) - 1 or f in nd["from"]:
                    out.append(label(nd["from"].get(f)))
            else:
                out.append(o)
        return _SUFFIX.sub(r"\1", op) + " " + ",".join(out)

    tline = lambda n: lines[nodes[n]["k"]]  # noqa: E731
    is_t = lambda p: p == "A" or p in num  # noqa: E731
    return {"version": VERSION, "chain": " ; ".join(show(n) for n in chain),
            "lines": sorted({tline(n) for n in chain}), "access": tline(access), "transmit": tline(transmit),
            "address_regs": {tline(n): sorted(r for r in nodes[n]["addr"] if is_t(nodes[n]["from"].get(r)))
                             for n in (access, transmit)}}


def of_rows(rows: list[dict]) -> list[dict]:
    """analyse() for rows with gated_body + lift; a row without a chain says why."""
    out = []
    codes = build_many([(r["gated_body"], r.get("attacker_reg", "r15")) for r in rows])
    for r, code in zip(rows, codes):
        try:
            if code is None:
                raise ChainError("does not assemble")
            out.append(analyse(r["gated_body"], r["lift"], r.get("attacker_reg", "r15"), code))
        except ChainError as e:
            out.append({"version": VERSION, "chain": None, "reason": str(e)})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("bodies", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rows = [json.loads(l) for f in a.bodies for l in open(f)]
    rows = [r for r in rows if r.get("status") == "wrappable"]
    res = of_rows(rows)
    c = collections.Counter(r["chain"] for r in res)
    none = c.pop(None, 0)
    print(f"{len(rows)} bodies, {len(c)} distinct chains, {none} without a chain")
    for s, n in c.most_common(10):
        print(f"{n:5d}  {s}")
    if a.out:
        Path(a.out).write_text("".join(json.dumps({"id": f"{r['cond']}_{r['wid']}", **x}) + "\n"
                                       for r, x in zip(rows, res)))


if __name__ == "__main__":
    main()
