"""Unicorn equivalence check for hw-rewrites@1 (oracle/translate/rewrite.py).

Prereg amendment 2026-12-18 (PHT round 5), item 3: a rewritten program must be
architecturally equivalent to the original on everything Spectector observes.
Both are run on the same inputs in Unicorn (no speculation) and compared on:

  * final general registers, except the scratch registers r8-r13, r15 (the
    rewritten run starts them at random values, the original at 0, so a rewrite
    that read a scratch register before writing it would show up);
  * final sandbox memory;
  * the sequence of memory accesses (load/store, address, size, stored value);
  * the control-flow trace: which original instruction executed, in order
    (every original instruction carries a `__rw_<k>` marker in both texts);
  * an exception, if either run raises one.

Flags are not compared at the end of a program: nothing reads them there. A
flag a later instruction reads is compared through that instruction's effect.
The per-rule unit gate (`unit_gate`) also compares the flags each rule claims
to define or preserve directly, on a one-instruction program.

Inputs follow Revizor df67198 (`input_*.bin`, 12288 bytes: main and faulty
sandbox areas, 4096 bytes each, then rax rbx rcx rdx rsi rdi and EFLAGS as
little-endian words): the recorded inputs of the program's violation directory
when found, topped up with generated inputs (Revizor-style repeated 32-bit
words, full 64-bit random words, and small or zero values) to at least
`n_min`.
"""
from __future__ import annotations

import random
import struct
from dataclasses import dataclass, field

from unicorn import (UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MODE_64, Uc,
                     UcError)
from unicorn import x86_const as X

from oracle.translate import asm as _asm
from oracle.translate.rewrite import rewrite

CODE = 0x400000
R14 = 0x1000000                 # sandbox base (main area); faulty area follows
REGION = (R14 - 0x4000, 0xC000)  # mapped data region: 16 KB below r14, 32 KB from r14
STACK = 0x2000000
INPUT_REGS = ("rax", "rbx", "rcx", "rdx", "rsi", "rdi")
SCRATCH = ("r8", "r9", "r10", "r11", "r12", "r13", "r15")
GPR = {"rax": X.UC_X86_REG_RAX, "rbx": X.UC_X86_REG_RBX, "rcx": X.UC_X86_REG_RCX,
       "rdx": X.UC_X86_REG_RDX, "rsi": X.UC_X86_REG_RSI, "rdi": X.UC_X86_REG_RDI,
       "rsp": X.UC_X86_REG_RSP, "rbp": X.UC_X86_REG_RBP, "r8": X.UC_X86_REG_R8,
       "r9": X.UC_X86_REG_R9, "r10": X.UC_X86_REG_R10, "r11": X.UC_X86_REG_R11,
       "r12": X.UC_X86_REG_R12, "r13": X.UC_X86_REG_R13, "r14": X.UC_X86_REG_R14,
       "r15": X.UC_X86_REG_R15}
FLAGBIT = {"C": 0, "P": 2, "A": 4, "Z": 6, "S": 7, "O": 11}
STATUS = sum(1 << b for b in FLAGBIT.values())


@dataclass
class Input:
    regs: dict
    flags: int
    mem: bytes                  # 8192 bytes at r14
    src: str = "generated"


def load_revizor_input(path) -> Input:
    b = open(path, "rb").read()
    g = struct.unpack("<7Q", b[8192:8192 + 56])
    return Input(dict(zip(INPUT_REGS, g[:6])), g[6], b[:8192], src="recorded")


def gen_inputs(n: int, seed: int) -> list[Input]:
    rng = random.Random(seed)
    special = [0, 0, 1, 2, 0xFFFF, 0xFFFFFFFF, (1 << 64) - 1, 1 << 63, 0x80, 0x8000, 0x80000000]
    special_b = [struct.pack("<Q", v) for v in special]
    out = []
    for j in range(n):
        style = j % 3
        if style == 0:      # Revizor-style: a 32-bit value repeated in both halves
            def word():
                v = rng.getrandbits(32)
                return v | (v << 32)
            mem = b"".join((lambda b: b + b)(rng.randbytes(4)) for _ in range(1024))
        elif style == 1:
            word = lambda: rng.getrandbits(64)
            mem = rng.randbytes(8192)
        else:               # small, zero, all ones, single bits
            word = lambda: rng.choice(special + [1 << rng.randrange(64), rng.getrandbits(8), rng.getrandbits(16)])
            mem = b"".join(rng.choice(special_b) if rng.random() < 0.5 else rng.randbytes(8) for _ in range(1024))
        regs = {r: word() for r in INPUT_REGS}
        out.append(Input(regs, rng.getrandbits(12) & STATUS, mem))
    return out


@dataclass
class Run:
    regs: dict = field(default_factory=dict)
    flags: int = 0
    mem: bytes = b""
    accesses: list = field(default_factory=list)
    trace: list = field(default_factory=list)
    error: str = ""


def assemble(text: str) -> tuple[bytes, dict[int, int]]:
    a = _asm.assemble(text)
    if not a.ok:
        raise ValueError(f"does not assemble: {a.error}")
    marks = {int(n[5:]): off for n, off in (a.symbols or {}).items() if n.startswith("__rw_")}
    return a.text, marks


class Runner:
    """One Unicorn instance per program text, reset for every input (creating and mapping
    a fresh instance per run costs far more than the run)."""

    def __init__(self, code: bytes, marks: dict[int, int], lock_idx: frozenset = frozenset()):
        self.code, self.lock_idx = code, lock_idx
        self.mu = mu = Uc(UC_ARCH_X86, UC_MODE_64)
        size = (len(code) + 0xFFF) & ~0xFFF or 0x1000
        mu.mem_map(CODE, size)
        mu.mem_write(CODE, code)
        mu.mem_map(REGION[0], REGION[1])
        mu.mem_map(STACK, 0x2000)
        self.at = {CODE + off: k for k, off in marks.items()}
        self.res = None
        self.cur = None
        mu.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, self._on_mem)
        mu.hook_add(UC_HOOK_CODE, self._on_code, begin=CODE, end=CODE + len(code))
        self._zero = bytes(REGION[1])

    def _on_mem(self, uc, access, addr, sz, value, _):
        if access == 16:        # UC_MEM_READ
            e = ("R", addr, sz)
            # Unicorn emulates a lock-prefixed read-modify-write as a compare-exchange loop and
            # reports the location read twice; keep one read per locked instruction and address
            acc = self.res.accesses
            if self.cur in self.lock_idx and len(acc) > self.start and acc[-1] == e:
                return
            self.res.accesses.append(e)
        else:
            self.res.accesses.append(("W", addr, sz, value & ((1 << (8 * sz)) - 1)))

    def _on_code(self, uc, addr, sz, _):
        k = self.at.get(addr)
        if k is not None:
            self.res.trace.append(k)
            self.cur = k
            self.start = len(self.res.accesses)

    def run(self, inp: Input, scratch: dict | None = None, max_steps: int = 20000) -> Run:
        mu = self.mu
        mu.mem_write(REGION[0], self._zero)
        mu.mem_write(R14, inp.mem)
        mu.mem_write(STACK, bytes(0x2000))
        for r in GPR.values():
            mu.reg_write(r, 0)
        for r, v in inp.regs.items():
            mu.reg_write(GPR[r], v)
        for r, v in (scratch or {}).items():
            mu.reg_write(GPR[r], v)
        mu.reg_write(GPR["r14"], R14)
        mu.reg_write(GPR["rsp"], STACK + 0x1000)
        mu.reg_write(GPR["rbp"], STACK + 0x1000)
        mu.reg_write(X.UC_X86_REG_EFLAGS, (inp.flags & STATUS) | 0x2)
        self.res = res = Run()
        self.cur, self.start = None, 0
        end = CODE + len(self.code)
        try:
            mu.emu_start(CODE, end, count=max_steps)
            if mu.reg_read(X.UC_X86_REG_RIP) != end:
                res.error = "did not reach the end"
        except UcError as e:
            res.error = str(e)
        res.regs = {r: mu.reg_read(c) for r, c in GPR.items()}
        res.flags = mu.reg_read(X.UC_X86_REG_EFLAGS)
        res.mem = bytes(mu.mem_read(REGION[0], REGION[1]))
        return res


def run(code: bytes, marks: dict[int, int], inp: Input, scratch: dict | None = None,
        max_steps: int = 20000) -> Run:
    return Runner(code, marks).run(inp, scratch, max_steps)


def lock_indices(text: str) -> frozenset:
    from oracle.translate.rewrite import parse
    _, ins = parse(text)
    return frozenset(k for k, x in enumerate([x for x in ins if x is not None]) if x.prefix == "lock")


def compare(a: Run, b: Run, flags: str = "") -> str:
    """'' if equivalent, else the first difference."""
    if a.error or b.error:
        return "" if a.error == b.error else f"exception: {a.error!r} vs {b.error!r}"
    if a.trace != b.trace:
        return f"control flow: {a.trace} vs {b.trace}"
    if a.accesses != b.accesses:
        for x, y in zip(a.accesses, b.accesses):
            if x != y:
                return f"memory access: {x} vs {y}"
        return f"memory access count: {len(a.accesses)} vs {len(b.accesses)}"
    for r in GPR:
        if r in SCRATCH:
            continue
        if a.regs[r] != b.regs[r]:
            return f"register {r}: {a.regs[r]:#x} vs {b.regs[r]:#x}"
    if a.mem != b.mem:
        return "memory contents"
    for f in flags:
        bit = 1 << FLAGBIT[f]
        if (a.flags & bit) != (b.flags & bit):
            return f"flag {f}F: {bool(a.flags & bit)} vs {bool(b.flags & bit)}"
    return ""


def equivalent(original: str, rewritten_marked: str, inputs: list[Input], flags: str = "",
               seed: int = 0, original_marked: str | None = None) -> dict:
    """Run both texts on every input; count mismatches."""
    c1, m1 = assemble(original_marked or original)
    c2, m2 = assemble(rewritten_marked)
    r1 = Runner(c1, m1, lock_indices(original))
    r2 = Runner(c2, m2)
    rng = random.Random(seed)
    n_bad, first = 0, ""
    for inp in inputs:
        a = r1.run(inp)
        b = r2.run(inp, {r: rng.getrandbits(64) for r in SCRATCH})
        d = compare(a, b, flags)
        if d:
            n_bad += 1
            first = first or f"{d} (input from {inp.src})"
    return {"n_inputs": len(inputs), "n_mismatch": n_bad, "first_mismatch": first}


def check_program(text: str, recorded: list[Input], n_min: int = 1000, seed: int = 20261218) -> dict:
    """Whole-program equivalence of `text` and its hw-rewrites@1 rewrite."""
    rw = rewrite(text, markers=True)
    orig_marked = _mark(text)
    inputs = list(recorded) + gen_inputs(max(0, n_min - len(recorded)), seed)
    r = equivalent(text, rw.text, inputs, seed=seed, original_marked=orig_marked)
    r["n_recorded"] = len(recorded)
    r["pass"] = r["n_mismatch"] == 0
    return r


def _mark(text: str) -> str:
    """The original text with a `__rw_<k>` marker before every instruction."""
    from oracle.translate.rewrite import parse
    lines, ins = parse(text)
    out, k = [], 0
    import re
    for j, ln in enumerate(lines):
        if ins[j] is not None:
            m = re.match(r"^(\s*[\w.$]+:)\s*(\S.*)$", ln)
            if m:
                out.append(m.group(1))
                ln = "\t" + m.group(2)
            out.append(f"__rw_{k}:")
            k += 1
        out.append(ln)
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------------------
# per-rule unit gate
# ---------------------------------------------------------------------------
def _forms() -> list[tuple[str, str, str, str]]:
    """(rule, form name, program text, flags to compare directly)."""
    F = []
    regs16 = {"w": "%dx", "l": "%edx", "q": "%rdx"}
    offs = {"w": "%si", "l": "%esi", "q": "%rsi"}
    W = {"w": 16, "l": 32, "q": 64}
    for op in ("bt", "bts", "btr", "btc"):
        for s in "wlq":
            for k in (0, 5, W[s] - 1, 212):
                F.append(("A1.bt", f"{op}{s} imm({k}),reg", f"\t{op}{s}\t${k}, {regs16[s]}\n", "C"))
                F.append(("A1.bt", f"{op}{s} imm({k}),mem", f"\t{op}{s}\t${k}, 4096(%r14,%rbx)\n", "C"))
            F.append(("A1.bt", f"{op}{s} reg,reg", f"\t{op}{s}\t{offs[s]}, {regs16[s]}\n", "C"))
            F.append(("A1.bt", f"{op}{s} reg,reg(rcx base)",
                      f"\t{op}{s}\t{offs[s]}, {regs16[s].replace('d', 'c', 1)}\n", "C"))
            F.append(("A1.bt", f"{op}{s} reg(rcx),reg",
                      f"\t{op}{s}\t{offs[s].replace('si', 'cx')}, {regs16[s]}\n", "C"))
            F.append(("A1.bt", f"{op}{s} reg,mem", f"\t{op}{s}\t{offs[s]}, 4096(%r14,%rbx)\n", "C"))
            F.append(("A1.bt", f"{op}{s} reg,mem(rcx index)", f"\t{op}{s}\t{offs[s]}, 4096(%r14,%rcx)\n", "C"))
            F.append(("A1.bt", f"lock {op}{s} imm,mem", f"\tlock\t{op}{s}\t$3, 4096(%r14,%rbx)\n", "C")) if op != "bt" else None
    for op in ("bsf", "bsr"):
        for s in "wlq":
            F.append(("A1.bsf", f"{op}{s} reg,reg", f"\t{op}{s}\t{offs[s]}, {regs16[s]}\n", "Z"))
            F.append(("A1.bsf", f"{op}{s} reg,same", f"\t{op}{s}\t{regs16[s]}, {regs16[s]}\n", "Z"))
            F.append(("A1.bsf", f"{op}{s} mem,reg", f"\t{op}{s}\t4096(%r14,%rbx), {regs16[s]}\n", "Z"))
    for s, r in (("q", "%rdx"), ("l", "%edx"), ("q", "%rcx"), ("l", "%esi")):
        F.append(("A1.bswap", f"bswap{s} {r}", f"\tbswap{s}\t{r}\n", ""))
    for op in ("sets", "setns"):
        for r in ("%al", "%cl", "%dl", "%bl", "%sil", "%dil"):
            F.append(("A1.sets", f"{op} {r}", f"\t{op}\t{r}\n", "CPAZSO"))
    for op in ("cbtw", "cwtl", "cltq"):
        F.append(("A1.sext.movs", op, f"\t{op}\n", "CPAZSO"))
    for op in ("cwtd", "cltd", "cqto"):
        F.append(("A1.sext.shift", op, f"\t{op}\n", ""))
    F.append(("A1.jnp", "jnp", "\tjnp\t.Lt\n\tmovq\t$1, %rax\n.Lt:\n\tnop\n", "CPAZSO"))
    F.append(("A1.jnp", "jnp to end", "\tjnp\t.Lend\n\tmovq\t$1, %rax\n.Lend:\n", "CPAZSO"))
    for op in ("add", "adc", "sub", "sbb", "and", "or", "xor"):
        for s in "bwlq":
            src = {"b": "%dl", "w": "%dx", "l": "%edx", "q": "%rdx"}[s]
            F.append(("A0.lock", f"lock {op}{s} reg,mem", f"\tlock\t{op}{s}\t{src}, 4096(%r14,%rbx)\n", "CPAZSO"))
            F.append(("A0.lock", f"lock {op}{s} imm,mem", f"\tlock\t{op}{s}\t$-7, 4096(%r14,%rbx)\n", "CPAZSO"))
    for op in ("inc", "dec", "neg", "not"):
        for s in "bwlq":
            # Unicorn computes SF and PF wrongly for a lock-prefixed neg (its atomic path); the
            # flags of the rewritten neg are checked against the x86 definition instead (_neg_ref)
            F.append(("A0.lock", f"lock {op}{s} mem", f"\tlock\t{op}{s}\t4096(%r14,%rbx)\n",
                      "" if op == "neg" else "CPAZSO"))
    return [f for f in F if f]


def _unit_inputs(n: int, seed: int, form: str) -> list[Input]:
    """Generated inputs; the sandbox index rbx/rcx is bounded so every access stays mapped,
    and a register bit offset on memory is bounded to +-32767 bits (sign kept)."""
    ins = gen_inputs(n, seed)
    rng = random.Random(seed + 1)
    for x in ins:
        x.regs["rbx"] &= 0xFF8
        if "rcx index" in form:
            x.regs["rcx"] &= 0xFF8
        if "reg,mem" in form:
            v = rng.randrange(-32767, 32768)
            x.regs["rsi"] = (x.regs["rsi"] & ~0xFFFFFFFF if "l reg" in form or "l\t" in form else
                             x.regs["rsi"] & ~0xFFFF) | (v & (0xFFFFFFFF if "l reg" in form else 0xFFFF))
            if form.startswith(("btq", "btsq", "btrq", "btcq")):
                x.regs["rsi"] = v & ((1 << 64) - 1)
            elif form.startswith(("btl", "btsl", "btrl", "btcl")):
                x.regs["rsi"] = (rng.getrandbits(32) << 32) | (v & 0xFFFFFFFF)
            else:
                x.regs["rsi"] = (rng.getrandbits(48) << 16) | (v & 0xFFFF)
    return ins


def _unit_one(args) -> dict:
    j, (rule, form, text, flags), n, seed = args
    rw = rewrite(text, markers=True)
    if rw.abstain or not rw.changed:
        return {"rule": rule, "form": form, "n_inputs": 0, "n_mismatch": 0, "pass": False,
                "first_mismatch": "rewrite did not apply: " + "; ".join(rw.abstain)}
    inputs = _unit_inputs(n, seed + j, form)
    r = equivalent(text, rw.text, inputs, flags=flags, seed=seed + j, original_marked=_mark(text))
    if form.startswith("lock neg"):
        bad, first = _neg_ref(rw.text, inputs, {"b": 8, "w": 16, "l": 32, "q": 64}[form[8]])
        r["flags_vs_x86_definition"] = {"n_mismatch": bad, "first_mismatch": first}
        r["n_mismatch"] += bad
        r["first_mismatch"] = r["first_mismatch"] or first
        flags = "CPZSO vs the x86 definition of neg"
    return {"rule": rule, "form": form, "flags_compared": flags, **r, "pass": r["n_mismatch"] == 0,
            "n_ins_after": rw.n_ins_after}


def _neg_ref(rewritten: str, inputs: list[Input], w: int) -> tuple[int, str]:
    """Flags after the rewritten `neg` against the SDM: CF = (x != 0), ZF, SF from the
    result, OF = (x == 1 << (w-1)), PF = even parity of the result's low byte."""
    c, m = assemble(rewritten)
    R = Runner(c, m)
    bad, first = 0, ""
    for inp in inputs:
        off = 4096 + inp.regs["rbx"]
        x = int.from_bytes(inp.mem[off:off + w // 8], "little")
        res = (-x) & ((1 << w) - 1)
        exp = {"C": x != 0, "Z": res == 0, "S": bool(res >> (w - 1)), "O": x == 1 << (w - 1),
               "P": bin(res & 0xFF).count("1") % 2 == 0}
        f = R.run(inp).flags
        for k, v in exp.items():
            if bool(f & (1 << FLAGBIT[k])) != v:
                bad += 1
                first = first or f"flag {k}F of neg{w} on {x:#x}: {not v} vs {v}"
                break
    return bad, first


def unit_gate(n: int = 1000, seed: int = 20261218, jobs: int = 4) -> list[dict]:
    """Every rule on every operand form, n generated inputs each."""
    import concurrent.futures as cf
    work = [(j, f, n, seed) for j, f in enumerate(_forms())]
    with cf.ProcessPoolExecutor(jobs) as ex:
        return list(ex.map(_unit_one, work))
