"""Exact rewrites of instructions upstream Spectector cannot read (tiers A0 + A1).

Ticket "Spectector rewrites A0+A1 for the V1 hardware programs"
(.scratch/label-verification-replan/issues/49-spectector-rewrites-a0-a1.md);
plan `oracle/translate/coverage_plan/plan.md` section 2; prereg amendment
2026-12-18 (PHT round 5). Rule set `hw-rewrites@1`.

The translation layer's fidelity rule (identical .text bytes) cannot hold for a
rewrite. This pass replaces it, for the instructions below only, by a weaker,
named rule: the rewritten program must be architecturally equivalent to the
original on everything Spectector observes (register and memory values, flags
that a later instruction reads, the sequence of memory addresses accessed, and
control flow). Equivalence is checked by `oracle/translate/rewrite_equiv.py`
(Unicorn) and each rule is gated before use (`gate()` below).

Rules (each written with 64-bit operations and explicit masks, so that the
value Spectector computes in its size-free 64-bit model equals the x86 value
given the same full-width inputs):

  A0.lock   drop the `lock` prefix (bytes equal after removing F0).
  A1.bt     bt/bts/btr/btc, immediate or register bit offset, register or
            memory base. Register offset on memory addresses
            base + (sext(off) >>s log2(w)) * (w/8); the rewrite computes that
            address and loads/stores there once. CF is put in Spectector's flag
            state as `cmp $1, !bit` (c1 = !bit, c2 = 1; `b`/`ae` read it right).
  A1.bsf    bsf/bsr: branchless popcount; ZF via `cmp $0, src`; dst kept when
            src = 0 (64-bit cmov).
  A1.bswap  bswap r64 / r32 by shift/and/or.
  A1.sets   sets/setns: `movb $0, dst8; mov; movb $1, %r15b; cmovs/cmovns`.
  A1.sext   cbtw/cwtl/cltq -> movsbw/movswl/movslq (flag-free);
            cwtd/cltd/cqto -> shifts and masks (write flags).
  A1.jnp    `jnp L` -> `jp .Lskip; jmp L; .Lskip:`.

A rewrite that changes flags the original does not (or defines flags the
original leaves undefined) is applied only where those flags are dead, in the
x86 sense (a later instruction reads them before they are written) and in
Spectector's flag model (its `c1, c2` pair is read by a later cmov/set/jcc/sbb
before a Spectector flag writer). Otherwise the program keeps abstaining, with
the reason recorded. Scratch registers r8-r13 and r15 must be unused by the
program (Revizor programs never use them); rcx is borrowed for shift counts
and restored.

Window accounting: every rewrite lengthens the program in muAsm steps.
`window()` gives, per conditional branch, the longest muAsm path from it to the
end of the program before and after the rewrite. A program abstains when that
path reaches Spectector's speculative window (200 steps, the upstream default
round 3 ran with) after the rewrite and the rewrite added steps on it.

    python3 -m oracle.translate.rewrite FILE.s        # print rewritten text and report
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

VERSION = "hw-rewrites@1"
WINDOW = 200                       # upstream Spectector default (`window_size=200` in round 3 stdout)
SCRATCH = ("r8", "r9", "r10", "r11", "r12", "r13", "r15")
FLAGS = frozenset("CPAZSO")

# ---------------------------------------------------------------------------
# registers
# ---------------------------------------------------------------------------
_LEGACY = {
    "rax": ("al", "ax", "eax"), "rbx": ("bl", "bx", "ebx"), "rcx": ("cl", "cx", "ecx"),
    "rdx": ("dl", "dx", "edx"), "rsi": ("sil", "si", "esi"), "rdi": ("dil", "di", "edi"),
    "rsp": ("spl", "sp", "esp"), "rbp": ("bpl", "bp", "ebp"),
}
REG64: dict[str, tuple[str, int]] = {}
for _r, (_b, _w, _d) in _LEGACY.items():
    REG64.update({_r: (_r, 64), _d: (_r, 32), _w: (_r, 16), _b: (_r, 8)})
for _n in range(8, 16):
    _r = f"r{_n}"
    REG64.update({_r: (_r, 64), _r + "d": (_r, 32), _r + "w": (_r, 16), _r + "b": (_r, 8)})
for _h, _r in (("ah", "rax"), ("bh", "rbx"), ("ch", "rcx"), ("dh", "rdx")):
    REG64[_h] = (_r, 8)

_SIZE = {"b": 8, "w": 16, "l": 32, "q": 64}
_SCRATCH_RX = re.compile(r"%r(?:8|9|1[0-3]|15)[bwd]?\b")


def reg(op: str) -> tuple[str, int] | None:
    """('rax', 32) for '%eax'; None if `op` is not a register."""
    op = op.strip()
    return REG64.get(op[1:]) if op.startswith("%") else None


def sub(r64: str, width: int) -> str:
    """Name of the `width`-bit view of 64-bit register `r64` (with %)."""
    if r64 in _LEGACY:
        b, w, d = _LEGACY[r64]
        return "%" + {64: r64, 32: d, 16: w, 8: b}[width]
    return "%" + r64 + {64: "", 32: "d", 16: "w", 8: "b"}[width]


def kind(op: str) -> str:
    op = op.strip()
    return "imm" if op.startswith("$") else "reg" if op.startswith("%") else "mem"


def imm(op: str) -> int:
    return int(op.strip()[1:], 0)


# ---------------------------------------------------------------------------
# parsing
# ---------------------------------------------------------------------------
_LABEL = re.compile(r"^\s*([\w.$]+):\s*$")


@dataclass
class Ins:
    line: int            # index in the line list
    mn: str              # mnemonic, lower case, without prefix
    ops: list[str]
    prefix: str = ""     # "lock" or ""

    @property
    def text(self) -> str:
        return "\t" + (self.prefix + "\t" if self.prefix else "") + self.mn + ("\t" + ", ".join(self.ops) if self.ops else "")


def split_ops(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def parse(text: str) -> tuple[list[str], list[Ins | None]]:
    """Lines (comments stripped) and, per line, the instruction on it or None."""
    lines, ins = [], []
    for i, raw in enumerate(text.splitlines()):
        ln = raw.split("#", 1)[0].rstrip()
        lines.append(ln)
        s = ln.strip()
        if not s or _LABEL.match(ln) or s.startswith("."):
            ins.append(None)
            continue
        toks = s.split(None, 1)
        pre = ""
        if toks[0].lower() in ("lock",):
            pre = "lock"
            toks = toks[1].split(None, 1) if len(toks) > 1 else [""]
        mn = toks[0].lower()
        ops = split_ops(toks[1]) if len(toks) > 1 else []
        ins.append(Ins(i, mn, ops, pre))
    return lines, ins


# ---------------------------------------------------------------------------
# flag effects: x86 (reads, writes) and Spectector's c1/c2 model
# ---------------------------------------------------------------------------
_CC_X86 = {"e": "Z", "z": "Z", "ne": "Z", "nz": "Z", "b": "C", "c": "C", "nae": "C", "ae": "C", "nb": "C",
           "nc": "C", "a": "CZ", "nbe": "CZ", "be": "CZ", "na": "CZ", "l": "SO", "nge": "SO", "ge": "SO",
           "nl": "SO", "le": "ZSO", "ng": "ZSO", "g": "ZSO", "nle": "ZSO", "s": "S", "ns": "S",
           "p": "P", "pe": "P", "np": "P", "po": "P", "o": "O", "no": "O"}
# Spectector's condition for each cc (x86_table.pl); None = not modelled
_CC_SPEC = {"e": "=", "z": "=", "ne": "\\=", "nz": "\\=", "b": "ul", "c": "ul", "nae": "ul",
            "ae": "uge", "nb": "uge", "nc": "uge", "a": "ug", "nbe": "ug", "be": "ule", "na": "ule",
            "l": "<", "nge": "<", "ge": ">=", "nl": ">=", "le": "=<", "ng": "=<", "g": ">", "nle": ">",
            "s": "<", "ns": ">=", "p": "parity", "pe": "parity"}

_WRITE_ALL = re.compile(r"^(add|sub|adc|sbb|and|or|xor|cmp|test|neg)[bwlq]?$")
_INCDEC = re.compile(r"^(inc|dec)[bwlq]?$")
_MUL = re.compile(r"^i?mul[bwlq]?$")
_SHIFT = re.compile(r"^(shl|shr|sar|sal|rol|ror)[bwlq]?$")
_NOFLAG = re.compile(r"^(mov\w*|lea[wlq]?|xchg[bwlq]?|nop\w*|lfence|mfence|sfence|jmp[q]?|not[bwlq]?|"
                     r"bswap[lq]?|cbtw|cwtl|cltq|cwtd|cltd|cqto|push[wq]?|pop[wq]?)$")
_BT = re.compile(r"^(bt[crs]?)([wlq])$")
_BS = re.compile(r"^(bs[fr])([wlq])$")
_SPEC_WRITE = re.compile(r"^(cmp|test|add|adc|sub|sbb|xor|inc|dec|not|shl|shr|sar|sal)[bwlq]?$")


def cc_of(mn: str) -> tuple[str, str] | None:
    """('j'|'set'|'cmov', cc) for a conditional instruction."""
    if mn.startswith("cmov"):
        cc = mn[4:]
        if cc not in _CC_X86:
            cc = cc[:-1] if cc[:-1] in _CC_X86 else cc
        return ("cmov", cc) if cc in _CC_X86 else None
    if mn.startswith("set") and mn[3:] in _CC_X86:
        return ("set", mn[3:])
    if mn.startswith("j") and not mn.startswith("jmp") and mn[1:] in _CC_X86:
        return ("j", mn[1:])
    return None


def x86_flags(i: Ins) -> tuple[set, set]:
    """(flags read, flags written: defined or undefined) by one instruction.
    Unknown instructions read every flag and write none (conservative for liveness)."""
    mn = i.mn
    c = cc_of(mn)
    if c:
        return set(_CC_X86[c[1]]), set()
    if _WRITE_ALL.match(mn):
        return ({"C"} if mn.startswith(("adc", "sbb")) else set()), set(FLAGS)
    if _INCDEC.match(mn):
        return set(), set(FLAGS - {"C"})
    if _MUL.match(mn):
        return set(), set(FLAGS)            # C,O defined; S,Z,A,P undefined
    if _SHIFT.match(mn):
        # a count of 0 leaves the flags alone; only a non-zero immediate count surely writes them
        if i.ops and kind(i.ops[0]) == "imm" and imm(i.ops[0]) & 63:
            return set(), set(FLAGS)
        if len(i.ops) == 1:
            return set(), set(FLAGS)
        return set(), set()
    if _BT.match(mn):
        return set(), set(FLAGS - {"Z"})
    if _BS.match(mn):
        return set(), set(FLAGS)
    if _NOFLAG.match(mn):
        return set(), set()
    return set(FLAGS), set()


def spec_flags(i: Ins) -> tuple[str | None, bool]:
    """(condition read from Spectector's c1/c2, or 'any' / None; writes c1/c2?).
    Natural Spectector model of the rewritten instructions: bt* and bs* write the
    flag state (their rewrites end with a compare); bswap and the sign-extends do not."""
    mn = i.mn
    c = cc_of(mn)
    if c:
        return _CC_SPEC.get(c[1], "any"), False
    if mn.startswith("sbb"):
        return "ul", True
    if _SPEC_WRITE.match(mn) or _BT.match(mn) or _BS.match(mn):
        return None, True
    if (_WRITE_ALL.match(mn) or _MUL.match(mn) or _SHIFT.match(mn) or _NOFLAG.match(mn)
            or mn.startswith(("neg",))):
        return None, False
    return "any", False


# ---------------------------------------------------------------------------
# control-flow graph over instructions
# ---------------------------------------------------------------------------
def cfg(lines: list[str], ins: list[Ins | None]) -> tuple[list[int], dict[int, list[int | None]]]:
    """Instruction line indices in order, and successors per instruction (None = exit
    or an undeclared target)."""
    order = [k for k, x in enumerate(ins) if x is not None]
    label_at: dict[str, int | None] = {}
    pending: list[str] = []
    for k, ln in enumerate(lines):
        m = _LABEL.match(ln)
        if m:
            pending.append(m.group(1))
        elif ins[k] is not None:
            for lab in pending:
                label_at[lab] = k
            pending = []
    for lab in pending:
        label_at[lab] = None                     # label at the end: exit
    succ: dict[int, list[int | None]] = {}
    for n, k in enumerate(order):
        nxt = order[n + 1] if n + 1 < len(order) else None
        x = ins[k]
        if x.mn in ("jmp", "jmpq"):
            t = x.ops[0] if x.ops else ""
            succ[k] = [label_at[t]] if t in label_at else ["?"]
        elif cc_of(x.mn) and cc_of(x.mn)[0] == "j":
            t = x.ops[0] if x.ops else ""
            succ[k] = [nxt, label_at[t] if t in label_at else "?"]
        elif x.mn.startswith(("ret", "loop", "jrcxz", "jecxz")):
            succ[k] = ["?"]
        else:
            succ[k] = [nxt]
    return order, succ


def x86_live_out(lines, ins) -> dict[int, set]:
    order, succ = cfg(lines, ins)
    live_in = {k: set() for k in order}
    changed = True
    while changed:
        changed = False
        for k in reversed(order):
            out = set()
            for s in succ[k]:
                out |= set(FLAGS) if s == "?" else (live_in[s] if s is not None else set())
            r, w = x86_flags(ins[k])
            new = r | (out - w)
            if new != live_in[k]:
                live_in[k] = new
                changed = True
    out_map = {}
    for k in order:
        out = set()
        for s in succ[k]:
            out |= set(FLAGS) if s == "?" else (live_in[s] if s is not None else set())
        out_map[k] = out
    return out_map


def spec_readers_after(lines, ins, k0: int) -> set:
    """Conditions with which Spectector reads c1/c2 after instruction k0, before a writer."""
    order, succ = cfg(lines, ins)
    seen, conds, stack = set(), set(), [s for s in succ[k0]]
    while stack:
        k = stack.pop()
        if k is None or k in seen:
            continue
        if k == "?":
            conds.add("any")
            continue
        seen.add(k)
        r, w = spec_flags(ins[k])
        if r:
            conds.add(r)
        if not w:
            stack.extend(succ[k])
    return conds


# ---------------------------------------------------------------------------
# the rules
# ---------------------------------------------------------------------------
class Abstain(Exception):
    pass


def _dec(v: int) -> str:
    """Decimal immediate, signed 64-bit (Spectector's parser reads decimal)."""
    v &= (1 << 64) - 1
    return str(v - (1 << 64) if v >> 63 else v)


def _movabs(v: int, r: str) -> str:
    return f"\tmovabsq\t${_dec(v)}, %{r}"


def _mask_to(r64: str, width: int, tmp: str) -> list[str]:
    """Clear the bits of %r64 above `width` (explicit, so Spectector truncates too)."""
    if width == 64:
        return []
    if width == 16 or width == 8:
        return [f"\tandq\t${(1 << width) - 1}, %{r64}"]
    return [_movabs((1 << width) - 1, tmp), f"\tandq\t%{tmp}, %{r64}"]


def r_lock(i: Ins) -> list[str]:
    return [Ins(i.line, i.mn, i.ops).text]


def _bt_modify(op: str, mask_reg: str, dst: str) -> list[str]:
    if op == "bts":
        return [f"\torq\t%{mask_reg}, %{dst}"]
    if op == "btc":
        return [f"\txorq\t%{mask_reg}, %{dst}"]
    if op == "btr":
        return [f"\tandq\t%{mask_reg}, %{dst}"]      # mask_reg already holds ~(1 << k)
    return []


def r_bt(i: Ins) -> list[str]:
    m = _BT.match(i.mn)
    op, w = m.group(1), _SIZE[m.group(2)]
    off, base = i.ops
    out: list[str] = []
    lg = {16: 4, 32: 5, 64: 6}[w]
    modify = op != "bt"
    if kind(off) == "imm":
        k = imm(off) % w
        if kind(base) == "reg":
            b64, bw = reg(base)
            if b64 in SCRATCH or bw != w:
                raise Abstain(f"unexpected bt operand {base}")
            out += [f"\tmovq\t%{b64}, %r8", f"\tshrq\t${k}, %r8", "\tandq\t$1, %r8", "\txorq\t$1, %r8"]
            if modify:
                if w == 32:
                    out += _mask_to(b64, 32, "r10")
                mask = ((1 << 64) - 1) ^ (1 << k) if op == "btr" else (1 << k)
                out += [_movabs(mask, "r9")] + _bt_modify(op, "r9", b64)
            out += ["\tcmpq\t$1, %r8"]
            return out
        # memory base, immediate offset: one load and (bts/btr/btc) one store at the same address
        out += [f"\tleaq\t{base}, %r12"]
        out += _load_w("(%r12)", w)
        out += ["\tmovq\t%r10, %r8", f"\tshrq\t${k}, %r8", "\tandq\t$1, %r8", "\txorq\t$1, %r8"]
        if modify:
            mask = ((1 << 64) - 1) ^ (1 << k) if op == "btr" else (1 << k)
            out += [_movabs(mask, "r9")] + _bt_modify(op, "r9", "r10") + _store_w("(%r12)", w)
        out += ["\tcmpq\t$1, %r8"]
        return out
    # register bit offset
    o64, ow = reg(off)
    if o64 in SCRATCH or ow != w:
        raise Abstain(f"unexpected bt offset {off}")
    if kind(base) == "reg":
        b64, bw = reg(base)
        if b64 in SCRATCH or bw != w:
            raise Abstain(f"unexpected bt operand {base}")
        out += [f"\tmovq\t%{b64}, %r8", f"\tmovq\t%{o64}, %r12", f"\tandq\t${w - 1}, %r12",
                "\tmovq\t%rcx, %r13", "\tmovq\t%r12, %rcx", "\tshrq\t%cl, %r8"]
        if modify:
            out += ["\tmovq\t$1, %r9", "\tshlq\t%cl, %r9"] + (["\tnotq\t%r9"] if op == "btr" else [])
        out += ["\tmovq\t%r13, %rcx", "\tandq\t$1, %r8", "\txorq\t$1, %r8"]
        if modify:
            if w == 32:
                out += _mask_to(b64, 32, "r10")
            out += _bt_modify(op, "r9", b64)
        out += ["\tcmpq\t$1, %r8"]
        return out
    # memory base, register offset: the bit string extends beyond the operand
    out += [f"\tmovq\t%{o64}, %r12"]
    if w < 64:
        out += [f"\tshlq\t${64 - w}, %r12", f"\tsarq\t${64 - w}, %r12"]      # sign-extend from w bits
    out += ["\tmovq\t%r12, %r11", f"\tsarq\t${lg}, %r11", f"\tleaq\t{base}, %r9",
            f"\tleaq\t(%r9,%r11,{w // 8}), %r9", f"\tandq\t${w - 1}, %r12"]
    out += _load_w("(%r9)", w)
    out += ["\tmovq\t%r10, %r8", "\tmovq\t%rcx, %r13", "\tmovq\t%r12, %rcx", "\tshrq\t%cl, %r8"]
    if modify:
        out += ["\tmovq\t$1, %r11", "\tshlq\t%cl, %r11"] + (["\tnotq\t%r11"] if op == "btr" else [])
    out += ["\tmovq\t%r13, %rcx", "\tandq\t$1, %r8", "\txorq\t$1, %r8"]
    if modify:
        out += _bt_modify(op, "r11", "r10") + _store_w("(%r9)", w)
    out += ["\tcmpq\t$1, %r8"]
    return out


def _load_w(addr: str, w: int) -> list[str]:
    """Load `w` bits at `addr` into %r10 (zero-extended)."""
    return {64: [f"\tmovq\t{addr}, %r10"], 32: [f"\tmovl\t{addr}, %r10d"],
            16: [f"\tmovzwl\t{addr}, %r10d"]}[w]


def _store_w(addr: str, w: int) -> list[str]:
    """Store the low `w` bits of %r10 at `addr`. Spectector has no %r10w, so a
    16-bit store goes through %cx (rcx saved in r13 and restored)."""
    if w == 64:
        return [f"\tmovq\t%r10, {addr}"]
    if w == 32:
        return [f"\tmovl\t%r10d, {addr}"]
    return ["\tmovq\t%rcx, %r13", "\tmovq\t%r10, %rcx", f"\tmovw\t%cx, {addr}", "\tmovq\t%r13, %rcx"]


_M1, _M2, _M4, _H01 = 0x5555555555555555, 0x3333333333333333, 0x0F0F0F0F0F0F0F0F, 0x0101010101010101


def _popcount_r9() -> list[str]:
    return ["\tmovq\t%r9, %r10", "\tshrq\t$1, %r10", _movabs(_M1, "r11"), "\tandq\t%r11, %r10",
            "\tsubq\t%r10, %r9",
            _movabs(_M2, "r11"), "\tmovq\t%r9, %r10", "\tandq\t%r11, %r10", "\tshrq\t$2, %r9",
            "\tandq\t%r11, %r9", "\taddq\t%r10, %r9",
            "\tmovq\t%r9, %r10", "\tshrq\t$4, %r10", "\taddq\t%r10, %r9", _movabs(_M4, "r11"),
            "\tandq\t%r11, %r9",
            _movabs(_H01, "r11"), "\timulq\t%r11, %r9", "\tshrq\t$56, %r9"]


def r_bs(i: Ins) -> list[str]:
    m = _BS.match(i.mn)
    op, w = m.group(1), _SIZE[m.group(2)]
    src, dst = i.ops
    d64, dw = reg(dst)
    if d64 in SCRATCH or dw != w:
        raise Abstain(f"unexpected {i.mn} destination {dst}")
    out: list[str] = []
    if kind(src) == "reg":
        s64, sw = reg(src)
        if s64 in SCRATCH or sw != w:
            raise Abstain(f"unexpected {i.mn} source {src}")
        out += [f"\tmovq\t%{s64}, %r8"] + _mask_to("r8", w, "r9")
    else:
        out += [{64: f"\tmovq\t{src}, %r8", 32: f"\tmovl\t{src}, %r8d", 16: f"\tmovzwl\t{src}, %r8d"}[w]]
        out += _mask_to("r8", w, "r9")
    if op == "bsf":
        out += ["\tmovq\t%r8, %r9", "\tnegq\t%r9", "\tandq\t%r8, %r9", "\tsubq\t$1, %r9"]
        out += _popcount_r9()
    else:
        out += ["\tmovq\t%r8, %r9"]
        for s in (1, 2, 4, 8, 16, 32):
            out += ["\tmovq\t%r9, %r10", f"\tshrq\t${s}, %r10", "\torq\t%r10, %r9"]
        out += _popcount_r9() + ["\tsubq\t$1, %r9"]
    if w == 16:
        out += [f"\tmovq\t%{d64}, %r10", "\tandq\t$-65536, %r10", "\torq\t%r9, %r10"]
    else:
        out += ["\tmovq\t%r9, %r10"]
    if w == 32:
        # a 32-bit destination is zero-extended even when the source is 0 and the value is kept
        # (Unicorn, Revizor's model); done with a mask so Spectector's 64-bit model agrees
        out += _mask_to(d64, 32, "r11")
    out += ["\tcmpq\t$0, %r8", f"\tcmovneq\t%r10, %{d64}"]
    return out


def r_bswap(i: Ins) -> list[str]:
    r64, w = reg(i.ops[0])
    if r64 in SCRATCH or w not in (32, 64):
        raise Abstain(f"unexpected bswap operand {i.ops[0]}")
    R = "%" + r64
    if w == 64:
        out = []
        for s, mask in ((8, 0x00FF00FF00FF00FF), (16, 0x0000FFFF0000FFFF)):
            out += [_movabs(mask, "r9"), f"\tmovq\t{R}, %r8", f"\tshrq\t${s}, %r8", "\tandq\t%r9, %r8",
                    f"\tandq\t%r9, {R}", f"\tshlq\t${s}, {R}", f"\torq\t%r8, {R}"]
        out += [f"\tmovq\t{R}, %r8", "\tshrq\t$32, %r8", f"\tshlq\t$32, {R}", f"\torq\t%r8, {R}"]
        return out
    out = _mask_to(r64, 32, "r9")
    out += [f"\tmovq\t{R}, %r8", "\tshrq\t$8, %r8", "\tandq\t$16711935, %r8", f"\tandq\t$16711935, {R}",
            f"\tshlq\t$8, {R}", f"\torq\t%r8, {R}",
            f"\tmovq\t{R}, %r8", "\tshrq\t$16, %r8", f"\tandq\t$65535, {R}", f"\tshlq\t$16, {R}",
            f"\torq\t%r8, {R}"]
    return out


def r_sets(i: Ins) -> list[str]:
    r64, w = reg(i.ops[0]) if kind(i.ops[0]) == "reg" else (None, 0)
    if r64 is None or w != 8 or i.ops[0] in ("%ah", "%bh", "%ch", "%dh") or r64 in SCRATCH:
        raise Abstain(f"unexpected {i.mn} operand {i.ops[0]}")
    cm = "cmovsq" if i.mn == "sets" else "cmovnsq"
    return [f"\tmovb\t$0, {i.ops[0]}", f"\tmovq\t%{r64}, %r15", "\tmovb\t$1, %r15b", f"\t{cm}\t%r15, %{r64}"]


def r_sext(i: Ins) -> list[str]:
    mn = i.mn
    if mn == "cbtw":
        return ["\tmovsbw\t%al, %ax"]
    if mn == "cwtl":
        return ["\tmovswl\t%ax, %eax"]
    if mn == "cltq":
        return ["\tmovslq\t%eax, %rax"]
    if mn == "cltd":
        return ["\tmovq\t%rax, %rdx", "\tshlq\t$32, %rdx", "\tsarq\t$63, %rdx"] + _mask_to("rdx", 32, "r8")
    if mn == "cwtd":
        return ["\tmovq\t%rax, %r8", "\tshlq\t$48, %r8", "\tsarq\t$63, %r8", "\tandq\t$65535, %r8",
                "\tandq\t$-65536, %rdx", "\torq\t%r8, %rdx"]
    if mn == "cqto":
        return ["\tmovq\t%rax, %rdx", "\tsarq\t$63, %rdx"]
    raise Abstain(f"unexpected {mn}")


def r_jnp(i: Ins, n: int) -> list[str]:
    lab = f".Ltr_jnp_{n}"
    return [f"\tjp\t{lab}", f"\tjmp\t{i.ops[0]}", f"{lab}:"]


# rule id, matcher, x86 flags the rewrite may leave live after it, Spectector conditions allowed
# to read its flag state afterwards (None = the rewrite writes no flag in either model)
RULES = {
    "A0.lock": None,
    "A1.bt": ({"C"}, {"ul", "uge"}),
    "A1.bsf": ({"Z"}, {"=", "\\="}),
    "A1.bswap": (set(), set()),
    "A1.sets": None,
    "A1.sext.movs": None,
    "A1.sext.shift": (set(), set()),
    "A1.jnp": None,
}


def rule_of(i: Ins) -> str | None:
    mn = i.mn
    if _BT.match(mn):
        return "A1.bt"
    if _BS.match(mn):
        return "A1.bsf"
    if re.match(r"^bswap[lq]?$", mn):
        return "A1.bswap"
    if mn in ("sets", "setns"):
        return "A1.sets"
    if mn in ("cbtw", "cwtl", "cltq"):
        return "A1.sext.movs"
    if mn in ("cwtd", "cltd", "cqto"):
        return "A1.sext.shift"
    if mn in ("jnp", "jpo"):
        return "A1.jnp"
    return None


@dataclass
class Result:
    text: str                                  # rewritten program (unchanged if nothing applied)
    changed: bool = False
    rules: dict = field(default_factory=dict)  # rule id -> number of sites
    abstain: list[str] = field(default_factory=list)
    n_ins_before: int = 0
    n_ins_after: int = 0
    window: dict = field(default_factory=dict)
    sites: list = field(default_factory=list)  # (line, original text, rule, replacement lines)
    version: str = VERSION

    @property
    def ok(self) -> bool:
        return self.changed and not self.abstain

    def to_dict(self):
        return {"version": self.version, "changed": self.changed, "rules": self.rules,
                "abstain": self.abstain, "n_ins_before": self.n_ins_before,
                "n_ins_after": self.n_ins_after, "window": self.window}


def rewrite(text: str, markers: bool = False) -> Result:
    """Apply hw-rewrites@1. With `markers`, every original instruction is preceded
    by a label `__rw_<k>:` (for the Unicorn equivalence check only)."""
    lines, ins = parse(text)
    res = Result(text=text)
    order = [k for k, x in enumerate(ins) if x is not None]
    res.n_ins_before = len(order)
    sites = [k for k in order if ins[k].prefix == "lock" or rule_of(ins[k])]
    if not sites:
        res.text = text
        return res
    res.changed = True
    if _SCRATCH_RX.search("\n".join(lines)):
        res.abstain.append("scratch register r8-r13/r15 used by the program")
    live = x86_live_out(lines, ins)
    repl: dict[int, list[str]] = {}
    jn = 0
    for k in sites:
        x = ins[k]
        cur = Ins(k, x.mn, x.ops)
        rules_here = []
        if x.prefix == "lock":
            rules_here.append("A0.lock")
        r = rule_of(cur)
        try:
            if r is None:
                new = r_lock(x)
            else:
                rules_here.append(r)
                spec = RULES[r]
                if spec is not None:
                    ok_x86, ok_spec = spec
                    bad = live[k] - ok_x86
                    if bad:
                        raise Abstain(f"line {k + 1} '{x.text.strip()}': x86 flags {''.join(sorted(bad))} "
                                      f"read later, the rewrite does not preserve them")
                    rd = spec_readers_after(lines, ins, k) - ok_spec
                    if rd:
                        raise Abstain(f"line {k + 1} '{x.text.strip()}': Spectector flag state read later "
                                      f"with condition(s) {sorted(rd)}, the rewrite does not preserve it")
                if r == "A1.bt":
                    new = r_bt(cur)
                elif r == "A1.bsf":
                    new = r_bs(cur)
                elif r == "A1.bswap":
                    new = r_bswap(cur)
                elif r == "A1.sets":
                    new = r_sets(cur)
                elif r.startswith("A1.sext"):
                    new = r_sext(cur)
                elif r == "A1.jnp":
                    new = r_jnp(cur, jn)
                    jn += 1
        except Abstain as e:
            res.abstain.append(str(e))
            continue
        for rr in rules_here:
            res.rules[rr] = res.rules.get(rr, 0) + 1
        repl[k] = new
        res.sites.append((k, x.text.strip(), rules_here, new))
    out = []
    for k, ln in enumerate(lines):
        if ins[k] is not None and markers:
            m = re.match(r"^(\s*[\w.$]+:)\s*(\S.*)$", ln)
            if m:
                out.append(m.group(1))
            out.append(f"__rw_{order.index(k)}:")
        if k in repl:
            m = re.match(r"^(\s*[\w.$]+:)\s*(\S.*)$", ln)
            if m and not markers:
                out.append(m.group(1))
            out.extend(repl[k])
        else:
            out.append(ln)
    res.text = "\n".join(out) + "\n"
    _, ins2 = parse(res.text)
    res.n_ins_after = sum(1 for x in ins2 if x is not None)
    res.window = window(lines, ins, repl)
    if res.window["abstain"]:
        res.abstain.append(res.window["abstain"])
    return res


# ---------------------------------------------------------------------------
# muAsm length model (port of muasm_translator x86_to_muasm.pl tr_ins) and window accounting
# ---------------------------------------------------------------------------
_MOVS = re.compile(r"^(mov\w*|lea[wlq]?)$")
_FLAGS2 = re.compile(r"^(add|adc|sub|xor|shl|shr|sar|sal)[bwlq]?$")
_NOFLAGS2 = re.compile(r"^(and|or|pand|andps|andpd)[bwlq]?$")
_CMP = re.compile(r"^(cmp|test|comis\w?|ucomis\w?)[bwlq]?$")
_EXP1F = re.compile(r"^(not|inc|dec)[bwlq]?$")
SPEC_SUPPORTED_EXTRA = re.compile(r"^(lfence|mfence|sfence|nop\w*|npad|cli|sti|hlt|ud2|leave|clflush|"
                                  r"cltd|cwtl|cltq|cdqe|cqto|cbtw)$")


from oracle.translate.gas import _CC_ALIASES, _SUPPORTED_CC  # noqa: E402

_CC_ALIAS_OK = {fam: {a for a, b in _CC_ALIASES.items() if b in _SUPPORTED_CC[fam]} for fam in _SUPPORTED_CC}


def muasm_len(i: Ins) -> int:
    """Number of muAsm instructions Spectector's translator emits for `i`
    (1 for an instruction it does not read: `unsupported_ins`)."""
    mn, ops = i.mn, i.ops
    if i.prefix:
        return 1
    nmem = sum(kind(o) == "mem" for o in ops)
    dst_mem = bool(ops) and kind(ops[-1]) == "mem"
    c = cc_of(mn)
    if c:
        fam, cc = c
        if fam == "j":
            return 3 if cc in ("p", "pe") else (2 if cc in _CC_SPEC else 1)
        if cc not in _SUPPORTED_CC[fam] and cc not in _CC_ALIAS_OK.get(fam, ()):
            return 1
        if fam == "cmov":
            return nmem + 2
        return 5 if dst_mem else 3
    if SPEC_SUPPORTED_EXTRA.match(mn):
        return 1
    if mn in ("jmp", "jmpq"):
        return 1
    if _MOVS.match(mn):
        return 1
    if re.match(r"^xchg[bwlq]?$", mn):
        return 3
    if _CMP.match(mn):
        return nmem + 2
    if _FLAGS2.match(mn) and len(ops) == 2:
        return 5 if dst_mem else (4 if nmem else 3)
    if _SHIFT.match(mn) and len(ops) == 1 and not mn.startswith(("rol", "ror")):
        return 5 if dst_mem else 3
    if _NOFLAGS2.match(mn) and len(ops) == 2:
        return 2 if dst_mem else (2 if nmem else 1)
    if re.match(r"^imul[bwlq]?$", mn):
        if len(ops) == 1:
            return 2 if dst_mem else 1
        return 1 + (1 if nmem else 0)
    if re.match(r"^mul[bwlq]?$", mn):
        return 1 + (1 if nmem else 0)
    if re.match(r"^neg[bwlq]?$", mn):
        return 2 if dst_mem else 1
    if _EXP1F.match(mn):
        return 5 if dst_mem else 3
    if mn.startswith("sbb") and len(ops) == 2:
        return 11 if dst_mem else (8 if nmem else 7)
    if re.match(r"^push[wq]?$", mn):
        return 2 + nmem
    if re.match(r"^pop[wq]?$", mn):
        return 2
    return 1


def window(lines, ins, repl: dict[int, list[str]], w: int = WINDOW) -> dict:
    """Longest muAsm path from each conditional branch to the end, before (each
    unsupported instruction = 1 step) and after the rewrite."""
    order, succ = cfg(lines, ins)
    before = {k: muasm_len(ins[k]) for k in order}
    after = {}
    for k in order:
        if k in repl:
            _, sub_ins = parse("\n".join(repl[k]))
            after[k] = sum(muasm_len(x) for x in sub_ins if x is not None)
        else:
            after[k] = before[k]
    memo_b, memo_a, state = {}, {}, {}

    def longest(k, wt, memo):
        if k is None:
            return 0
        if k == "?":
            return 0
        if k in memo:
            return memo[k]
        if state.get((id(memo), k)) == 1:
            raise ValueError("cycle")
        state[(id(memo), k)] = 1
        v = wt[k] + max(longest(s, wt, memo) for s in succ[k])
        state[(id(memo), k)] = 2
        memo[k] = v
        return v

    branches = [k for k in order if cc_of(ins[k].mn) and cc_of(ins[k].mn)[0] == "j"]
    try:
        per = [(k, longest(k, before, memo_b), longest(k, after, memo_a)) for k in branches]
    except ValueError:
        return {"abstain": "control-flow graph has a cycle; the window cannot be bounded",
                "max_before": None, "max_after": None, "steps_added": None}
    bad = [(k, b, a) for k, b, a in per if a >= w and a > b]
    total_b = sum(before.values())
    total_a = sum(after.values())
    return {"max_before": max((b for _, b, _ in per), default=0),
            "max_after": max((a for _, _, a in per), default=0),
            "steps_before": total_b, "steps_after": total_a, "steps_added": total_a - total_b,
            "n_branches": len(branches),
            "abstain": (f"window inflation: the longest muAsm path from the branch on line {bad[0][0] + 1} "
                        f"is {bad[0][2]} steps after the rewrite ({bad[0][1]} before), at or past the "
                        f"window of {w}") if bad else ""}


# ---------------------------------------------------------------------------
# gate: Unicorn equivalence per rule, then Spectector verdict probes
# ---------------------------------------------------------------------------
def gate(timeout: int = 300, jobs: int = 6, unicorn_rows: list | None = None) -> bool:
    """Per-rule gate (prereg amendment 2026-12-18, item 3), before any program is run:
    (1) Unicorn equivalence of every rule on every operand form, (2) Spectector
    verdict probes with the revizor-inputs@1 prologue. True if both pass.
    Writes oracle/translate/results/hw_rewrites_gate.jsonl.

        python3 -m oracle.translate.rewrite --gate
    """
    import json
    from pathlib import Path
    from oracle.translate import rewrite_equiv as E
    from oracle.translate.revizor_inputs import VERSION as PRO_VERSION, prologue
    from oracle.translate.spectector_run import Sample, run_batch
    root = Path(__file__).resolve().parent
    out = root / "results" / "hw_rewrites_gate.jsonl"
    rows, ok = [], True
    unit = unicorn_rows if unicorn_rows is not None else E.unit_gate()
    for r in unit:
        rows.append({"check": "unicorn", **r})
        ok &= r["pass"]
        print(f"unicorn  {r['rule']:16s} {r['form']:28s} {r['n_inputs']:5d} inputs  "
              f"{'PASS' if r['pass'] else 'FAIL ' + str(r['first_mismatch'])}")
    pdir = root / "probes" / "hw_rewrites"
    expected = {k: v for k, v in json.loads((pdir / "expected.json").read_text()).items()
                if not k.startswith("_")}
    samples, meta = [], {}
    for name in sorted(expected):
        text = (pdir / f"{name}.s").read_text()
        rw = rewrite(text)
        meta[name] = rw
        if rw.abstain or not rw.changed:
            continue
        samples.append(Sample(f"{name}__rewritten", rw.text, None, "SPECTRE_V1", prologue=prologue()))
        samples.append(Sample(f"{name}__original", text, None, "SPECTRE_V1", prologue=prologue()))
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(jobs) as ex:      # one container per probe
        done = ex.map(lambda s: run_batch([s], None, timeout=timeout, batch=f"hw_rewrites_gate/{s.sample_id}")[0],
                      samples)
        res = {r.sample_id: r for r in done}
    for name, exp in sorted(expected.items()):
        rw = meta[name]
        for mode in ("rewritten", "original"):
            r = res.get(f"{name}__{mode}")
            got = r.verdict if r else ("rewrite abstained: " + "; ".join(rw.abstain) if rw.abstain
                                       else "rewrite changed nothing")
            match = got == exp[mode]
            if mode == "rewritten" and not match:
                ok = False
            rows.append({"check": "spectector", "probe": name, "mode": mode, "expected": exp[mode],
                         "verdict": got, "match": match, "reasons": r.reasons if r else [],
                         "rules": rw.rules, "window": rw.window, "rewrite_version": VERSION,
                         "prologue_version": PRO_VERSION, "verifier_version": r.verifier_version if r else ""})
            print(f"probe    {name:28s} {mode:9s} expected {exp[mode]:8s} got {got}")
    with out.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print("GATE", "PASSED" if ok else "FAILED")
    return ok


def main(argv=None):
    import argparse
    import json
    import sys
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args(argv)
    if a.gate:
        sys.exit(0 if gate() else 1)
    for f in a.files:
        r = rewrite(open(f).read())
        print(r.text)
        print(json.dumps(r.to_dict(), indent=1))


if __name__ == "__main__":
    main()
