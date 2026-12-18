"""Exact flag rewrites for Spectector (rule set `hw-flags@1`), composed with hw-rewrites@1.

Ticket "Exact flag rewrites for Spectector (PHT round 6)"
(.scratch/label-verification-replan/issues/51-exact-flag-rewrites-round6.md).
The fault (ticket 50, `oracle/translate/flag_fault/`): upstream Spectector keeps one
flag pair (c1, c2). `cmp`/`test` set it exactly; `add adc sub sbb xor shl shr sar inc
dec not` set c1 = result, c2 = 0 (CF and OF lost); `neg and or mul imul` set nothing;
`adc` drops the carry-in from the value; parity is never exact; `js`/`jns` after
`cmp` read signed `<`.

This pass keeps the x86 flags that matter in a scratch register and restates every
mis-modelled condition right before its reader with a compare Spectector models
exactly. Derived from x86 semantics only (Intel SDM), not from any verdict.

  * **Fix readers (F).** A flag reader (jcc, cmovcc, setcc, adc, sbb) is fixed when
    Spectector's model of its condition differs from x86's on some path (census
    outcomes stale, spurious, const, approx_c, approx_o, approx_sf, parity, carry
    dropped), and every `set*`, `jnp`/`jp` and `adc`/`sbb` is fixed regardless.
  * **Materialised writers (M).** Every x86 writer that reaches a fix reader with a
    flag it reads. Its replacement loads its operands once (a memory operand by
    `leaq` then one sized load; a register by a 64-bit copy), computes the result in
    64-bit arithmetic with explicit masks (r11), computes the flags fix readers need
    from operands and result (formulas below) into r15 at their EFLAGS bit positions
    (C 0, P 2, Z 6, S 7, O 11), and writes the result back (a register by 64-bit
    merge, memory by one sized store at the same address). `cmp`/`test` write
    nothing back. Flags the writer keeps (CF across inc/dec, ZF across bt) keep their
    r15 bit.
  * **Reader code.** The condition is computed from r15 into r12 (0/1); a jcc becomes
    `cmpq $0, %r12; jne/je L`, a cmovcc `cmpq $0, %r12; cmovne/cmove`, a setcc a merge
    of r12 into the byte (or one byte store); adc/sbb take their carry-in from r15.
  * **Closure.** Every inserted block clobbers both the x86 flags and Spectector's
    c1/c2, so any reader whose flags flow through an inserted block is fixed too, and
    so on to a fixed point. A reader that is not fixed sees exactly the writer it saw
    before. After the rewrite, the census model is run on the output: any reader left
    inexact (other than operand width, ticket 50's separate finding) abstains.

Flag formulas (w = operand width, msb = bit w-1, a = destination before, b = source,
r = result, all masked to w bits):
  add/adc/inc  CF = msb((a&b) | ((a|b)&~r))   OF = msb((a^r)&(b^r))
  sub/sbb/cmp/dec/neg (neg: a = 0, b = operand)
               CF = msb((~a&b) | (~(a^b)&r))  OF = msb((a^b)&(a^r))
  and/or/xor/test  CF = OF = 0
  shl c        CF = bit w-c of a; OF (c = 1) = msb(r) ^ CF
  shr c        CF = bit c-1 of a; OF (c = 1) = msb(a)
  sar c        CF = bit c-1 of a; OF (c = 1) = 0
  all          ZF = (r == 0), SF = msb(r), PF = even parity of r's low byte
  bt*          CF = the bit (from hw-rewrites@1's !bit in r8); ZF kept
  bsf/bsr      ZF = (source == 0)
inc/dec keep CF. CF and OF carry over to adc/sbb unchanged (the formulas hold for any
carry-in). Unsupported writers (mul, imul, rotates, shifts by %cl, counts of 0 or at
least w, division) and flags x86 leaves undefined make the program abstain when a
fix reader needs them; so do high-byte registers (%ah ...) in a rewritten
instruction, a fix reader that can read the program's initial flags, and the scratch
registers r8-r13, r15 in the program.

    python3 -m oracle.translate.flags FILE.s
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from oracle.translate import rewrite as RW
from oracle.translate.flag_fault import census as C

VERSION = "hw-flags@1"
COMPOSED = f"{RW.VERSION}+{VERSION}"
H = "r15"
BIT = {"C": 0, "P": 2, "Z": 6, "S": 7, "O": 11}
FIX_OUTCOMES = {"stale", "spurious", "const", "approx_c", "approx_o", "approx_sf", "parity",
                "carry_in_dropped"}
ALLOWED_AFTER = {"exact", "entry"}
_HIGH = {"ah", "bh", "ch", "dh"}
_W = {"b": 8, "w": 16, "l": 32, "q": 64}

# writer families this pass can materialise
_ARITH = {"add", "adc", "sub", "sbb", "cmp", "and", "or", "xor", "test", "neg", "inc", "dec",
          "shl", "sal", "shr", "sar"}
_ADDLIKE = {"add", "adc", "inc"}
_SUBLIKE = {"sub", "sbb", "cmp", "dec", "neg"}
_LOGIC = {"and", "or", "xor", "test"}
_SHIFTS = {"shl", "sal", "shr", "sar"}
_NOWRITE = {"cmp", "test"}

# reader conditions: positive form (flags combined) and whether the cc is its negation
_POS = {"e": ("Z", False), "ne": ("Z", True), "b": ("C", False), "ae": ("C", True),
        "be": ("CZ", False), "a": ("CZ", True), "s": ("S", False), "ns": ("S", True),
        "l": ("SO", False), "ge": ("SO", True), "le": ("ZSO", False), "g": ("ZSO", True),
        "p": ("P", False), "np": ("P", True), "o": ("O", False), "no": ("O", True)}


class Abstain(Exception):
    pass


def canon(cc: str) -> str:
    return C._CANON.get(cc, cc)


# ---------------------------------------------------------------------------
# operands
# ---------------------------------------------------------------------------
def split_mn(mn: str) -> tuple[str | None, int]:
    """('add', 8) for 'addb'; (None, 0) if not a family this pass handles."""
    if mn in _ARITH:
        return mn, 0
    if mn[-1:] in _W and mn[:-1] in _ARITH:
        return mn[:-1], _W[mn[-1]]
    return None, 0


def op_width(ops: list[str], w: int) -> int:
    if w:
        return w
    for o in ops:
        r = RW.reg(o)
        if r:
            return r[1]
    raise Abstain("operand width unknown")


def _mask(r: str, w: int) -> list[str]:
    """Clear the bits of %r above w with 64-bit operations (Spectector computes the same)."""
    if w == 64:
        return []
    if w == 32:
        return [f"\tshlq\t$32, %{r}", f"\tshrq\t$32, %{r}"]
    return [f"\tandq\t${(1 << w) - 1}, %{r}"]


def _load(op: str, w: int, dst: str, addr: str | None) -> list[str]:
    """Value of operand `op` (width w), zero-extended, into %dst."""
    k = RW.kind(op)
    if k == "imm":
        v = RW.imm(op) & ((1 << w) - 1)
        return [f"\tmovabsq\t${RW._dec(v)}, %{dst}"]
    if k == "reg":
        r64, rw = RW.reg(op)
        if op.strip()[1:] in _HIGH:
            raise Abstain(f"high-byte register {op}")
        if r64 in RW.SCRATCH:
            raise Abstain(f"scratch register {op}")
        return [f"\tmovq\t%{r64}, %{dst}"] + _mask(dst, w)
    m = "(%" + addr + ")"
    ld = {8: f"\tmovzbl\t{m}, %{dst}d", 16: f"\tmovzwl\t{m}, %{dst}d", 32: f"\tmovl\t{m}, %{dst}d",
          64: f"\tmovq\t{m}, %{dst}"}[w]
    return [ld] + _mask(dst, w)


def _write_back(op: str, w: int, addr: str | None) -> list[str]:
    """Write r11 (already masked to w) to the destination operand."""
    k = RW.kind(op)
    if k == "reg":
        r64, rw = RW.reg(op)
        if op.strip()[1:] in _HIGH:
            raise Abstain(f"high-byte register {op}")
        R = "%" + r64
        if w in (64, 32):                      # 32-bit writes zero-extend; r11 is masked
            return [f"\tmovq\t%r11, {R}"]
        return [f"\tandq\t${-(1 << w)}, {R}", f"\torq\t%r11, {R}"]
    m = "(%" + addr + ")"
    if w == 8:
        return [f"\tmovb\t%r11b, {m}"]
    if w == 32:
        return [f"\tmovl\t%r11d, {m}"]
    if w == 64:
        return [f"\tmovq\t%r11, {m}"]
    # Spectector has no %r11w: store through %cx, rcx saved in r13 (address already in r8)
    return ["\tmovq\t%rcx, %r13", "\tmovq\t%r11, %rcx", f"\tmovw\t%cx, {m}", "\tmovq\t%r13, %rcx"]


def _msb_to(src: str, w: int, bit: int) -> list[str]:
    out = [f"\tshrq\t${w - 1}, %{src}", f"\tandq\t$1, %{src}"]
    if bit:
        out.append(f"\tshlq\t${bit}, %{src}")
    return out + [f"\torq\t%{src}, %{H}"]


def _zf_from(src: str) -> list[str]:
    return [f"\tmovq\t%{src}, %r12", "\tnegq\t%r12", f"\torq\t%{src}, %r12", "\tshrq\t$63, %r12",
            "\txorq\t$1, %r12", f"\tshlq\t${BIT['Z']}, %r12", f"\torq\t%r12, %{H}"]


def _flag_code(fam: str, w: int, need: set, shift_c: int = 0) -> list[str]:
    """Flags in `need` from r9 (a), r10 (b), r11 (r) into r15. Temps r12, r13."""
    if not need:
        return []
    clear = sum(1 << BIT[f] for f in need)
    out = [f"\tandq\t${~clear}, %{H}"]
    if "Z" in need:
        out += _zf_from("r11")
    if "S" in need:
        out += ["\tmovq\t%r11, %r12"] + _msb_to("r12", w, BIT["S"])
    if "P" in need:
        out += ["\tmovq\t%r11, %r12", "\tandq\t$255, %r12"]
        for s in (4, 2, 1):
            out += ["\tmovq\t%r12, %r13", f"\tshrq\t${s}, %r13", "\txorq\t%r13, %r12"]
        out += ["\tandq\t$1, %r12", "\txorq\t$1, %r12", f"\tshlq\t${BIT['P']}, %r12", f"\torq\t%r12, %{H}"]
    if "C" in need:
        if fam in _ADDLIKE:
            out += ["\tmovq\t%r9, %r12", "\torq\t%r10, %r12", "\tmovq\t%r12, %r13", "\tandq\t%r11, %r13",
                    "\txorq\t%r13, %r12", "\tmovq\t%r9, %r13", "\tandq\t%r10, %r13", "\torq\t%r13, %r12"]
            out += _msb_to("r12", w, BIT["C"])
        elif fam in _SUBLIKE:
            out += ["\tmovq\t%r9, %r12", "\tnotq\t%r12", "\tandq\t%r10, %r12", "\tmovq\t%r9, %r13",
                    "\txorq\t%r10, %r13", "\tnotq\t%r13", "\tandq\t%r11, %r13", "\torq\t%r13, %r12"]
            out += _msb_to("r12", w, BIT["C"])
        elif fam in _SHIFTS:
            pos = (w - shift_c) if fam in ("shl", "sal") else (shift_c - 1)
            out += ["\tmovq\t%r9, %r12"] + ([f"\tshrq\t${pos}, %r12"] if pos else []) + \
                   ["\tandq\t$1, %r12", f"\torq\t%r12, %{H}"]
        # logic: CF = 0 (cleared above)
    if "O" in need:
        if fam in _ADDLIKE:
            out += ["\tmovq\t%r9, %r12", "\txorq\t%r11, %r12", "\tmovq\t%r10, %r13", "\txorq\t%r11, %r13",
                    "\tandq\t%r13, %r12"] + _msb_to("r12", w, BIT["O"])
        elif fam in _SUBLIKE:
            out += ["\tmovq\t%r9, %r12", "\txorq\t%r10, %r12", "\tmovq\t%r9, %r13", "\txorq\t%r11, %r13",
                    "\tandq\t%r13, %r12"] + _msb_to("r12", w, BIT["O"])
        elif fam in ("shl", "sal"):
            # c = 1: OF = msb(r) ^ CF, and CF = bit w-1 of a
            out += ["\tmovq\t%r9, %r12", f"\tshrq\t${w - 1}, %r12", "\tmovq\t%r11, %r13",
                    f"\tshrq\t${w - 1}, %r13", "\txorq\t%r13, %r12", "\tandq\t$1, %r12",
                    f"\tshlq\t${BIT['O']}, %r12", f"\torq\t%r12, %{H}"]
        elif fam == "shr":
            out += ["\tmovq\t%r9, %r12"] + _msb_to("r12", w, BIT["O"])
        # sar c=1 and logic: OF = 0
    return out


def _result_code(fam: str, w: int, shift_c: int) -> list[str]:
    """r11 = result of fam on r9 (a), r10 (b), masked to w. adc/sbb read the carry-in
    from r15 before the flags are updated."""
    out = ["\tmovq\t%r9, %r11"]
    if fam in ("add", "adc", "inc"):
        out.append("\taddq\t%r10, %r11")
    elif fam in ("sub", "sbb", "cmp", "dec", "neg"):
        out.append("\tsubq\t%r10, %r11")
    elif fam in ("and", "test"):
        out.append("\tandq\t%r10, %r11")
    elif fam == "or":
        out.append("\torq\t%r10, %r11")
    elif fam == "xor":
        out.append("\txorq\t%r10, %r11")
    elif fam in ("shl", "sal"):
        out.append(f"\tshlq\t${shift_c}, %r11")
    elif fam == "shr":
        out.append(f"\tshrq\t${shift_c}, %r11")
    elif fam == "sar":
        if w < 64:
            out += [f"\tshlq\t${64 - w}, %r11", f"\tsarq\t${64 - w}, %r11"]
        out.append(f"\tsarq\t${shift_c}, %r11")
    if fam in ("adc", "sbb"):
        out += [f"\tmovq\t%{H}, %r12", "\tandq\t$1, %r12",
                ("\taddq" if fam == "adc" else "\tsubq") + "\t%r12, %r11"]
    return out + _mask("r11", w)


def writer_parts(x: RW.Ins) -> tuple[str, int, int, str | None, str | None]:
    """(family, width, shift count, source operand or None, destination operand or None)."""
    fam, w = split_mn(x.mn)
    if fam is None:
        raise Abstain(f"unsupported flag writer '{x.text.strip()}'")
    ops = x.ops
    shift_c = 0
    if fam in _SHIFTS:
        if len(ops) == 1:
            shift_c, src, dst = 1, None, ops[0]
        elif len(ops) == 2 and RW.kind(ops[0]) == "imm":
            src, dst = None, ops[1]
            w0 = op_width([dst], w)
            shift_c = RW.imm(ops[0]) & (63 if w0 == 64 else 31)
            if shift_c == 0 or shift_c >= w0:
                raise Abstain(f"shift count {shift_c} on width {w0} '{x.text.strip()}'")
        else:
            raise Abstain(f"shift by register '{x.text.strip()}'")
    elif fam in ("neg", "inc", "dec"):
        if len(ops) != 1:
            raise Abstain(f"unexpected operands '{x.text.strip()}'")
        src, dst = None, ops[0]
    else:
        if len(ops) != 2:
            raise Abstain(f"unexpected operands '{x.text.strip()}'")
        src, dst = ops
    w = op_width([o for o in (src, dst) if o], w)
    return fam, w, shift_c, src, dst


def writer_code(x: RW.Ins, need: set) -> list[str]:
    """Replacement of a materialised (or carry-reading) writer."""
    fam, w, shift_c, src, dst = writer_parts(x)
    mem = [o for o in (src, dst) if o and RW.kind(o) == "mem"]
    out: list[str] = []
    addr = None
    if mem:
        addr = "r8"
        out.append(f"\tleaq\t{mem[0]}, %r8")
    if fam == "neg":
        out += _load(dst, w, "r10", addr) + ["\tmovq\t$0, %r9"]
    else:
        out += _load(dst, w, "r9", addr)
        if fam in ("inc", "dec"):
            out.append("\tmovq\t$1, %r10")
        elif src is not None:
            out += _load(src, w, "r10", addr)
    out += _result_code(fam, w, shift_c)
    out += _flag_code(fam, w, need, shift_c)
    if fam not in _NOWRITE:
        out += _write_back(dst, w, addr)
    return out


def a1_flag_post(rule: str, need: set) -> list[str]:
    """Flags of an hw-rewrites@1 site into r15, after its replacement code."""
    if not need:
        return []
    if rule == "A1.bt":
        return [f"\tandq\t$-2, %{H}", "\tmovq\t%r8, %r12", "\txorq\t$1, %r12", f"\torq\t%r12, %{H}"]
    if rule == "A1.bsf":
        return [f"\tandq\t${~(1 << BIT['Z'])}, %{H}"] + _zf_from("r8")
    raise Abstain(f"no flag model for {rule}")


def cond_code(cc: str) -> tuple[list[str], bool]:
    """r12 = positive condition (0/1) from r15; True if `cc` is its negation."""
    flags, neg = _POS[canon(cc)]

    def get(f, r):
        out = [f"\tmovq\t%{H}, %{r}"]
        if BIT[f]:
            out.append(f"\tshrq\t${BIT[f]}, %{r}")
        return out + [f"\tandq\t$1, %{r}"]
    if flags in ("Z", "C", "S", "P", "O"):
        return get(flags, "r12"), neg
    if flags == "CZ":
        return get("C", "r12") + get("Z", "r13") + ["\torq\t%r13, %r12"], neg
    if flags == "SO":
        return get("S", "r12") + get("O", "r13") + ["\txorq\t%r13, %r12"], neg
    # ZSO
    return get("S", "r12") + get("O", "r13") + ["\txorq\t%r13, %r12"] + get("Z", "r13") + \
        ["\torq\t%r13, %r12"], neg


def reader_code(x: RW.Ins) -> list[str]:
    fam, cc = RW.cc_of(x.mn)
    body, neg = cond_code(cc)
    if fam == "j":
        return body + ["\tcmpq\t$0, %r12", f"\t{'je' if neg else 'jne'}\t{x.ops[0]}"]
    if fam == "cmov":
        sfx = x.mn[4 + len(cc):]
        return body + ["\tcmpq\t$0, %r12", f"\tcmov{'e' if neg else 'ne'}{sfx}\t" + ", ".join(x.ops)]
    # set
    dst = x.ops[0]
    if neg:
        body.append("\txorq\t$1, %r12")
    if RW.kind(dst) == "reg":
        r64, w = RW.reg(dst)
        if w != 8 or dst.strip()[1:] in _HIGH or r64 in RW.SCRATCH:
            raise Abstain(f"unexpected set operand {dst}")
        return body + [f"\tandq\t$-256, %{r64}", f"\torq\t%r12, %{r64}"]
    return body + [f"\tmovb\t%r12b, {dst}"]


# ---------------------------------------------------------------------------
# analysis
# ---------------------------------------------------------------------------
def x86_write(x: RW.Ins) -> tuple[set, set]:
    return C.x86_write(x)


def _is_reader(x: RW.Ins) -> tuple[str, str] | None:
    c = RW.cc_of(x.mn)
    if c:
        return c[0], canon(c[1])
    fam, _ = split_mn(x.mn)
    if fam in ("adc", "sbb"):
        return "carry", "b"
    return None


def reads_of(x: RW.Ins) -> set:
    r = _is_reader(x)
    return set(C._CC_X86[r[1]]) if r else set()


def a1_exact(rule: str | None) -> dict:
    """Flag -> conditions read exactly (both models) right after an hw-rewrites@1 site."""
    return {"A1.bt": {"C": {"b", "ae"}}, "A1.bsf": {"Z": {"e", "ne"}}}.get(rule, {})


A1_CLOBBER = {"A1.bt", "A1.bsf", "A1.bswap", "A1.sext.shift"}


def fix_seed(text: str, lines, ins) -> tuple[set, dict]:
    """Readers Spectector mis-models (census outcomes), as line indices, plus per-reader outcomes."""
    order = [k for k, x in enumerate(ins) if x is not None]
    cins, labels = C.parse(text)
    if len(cins) != len(order) or any(c.mn != ins[k].mn for c, k in zip(cins, order)):
        raise Abstain("census parse and rewrite parse disagree")
    a = C.analyse(text)
    seed, outs = set(), {}
    for r in a["readers"]:
        k = order[r["i"]]
        outs[k] = set(r["outcomes"])
        if outs[k] & FIX_OUTCOMES:
            seed.add(k)
    for k in order:
        rd = _is_reader(ins[k])
        if rd and (rd[0] in ("set", "carry") or rd[1] in ("p", "np")):
            seed.add(k)
    return seed, outs


def preds_of(order, succ) -> dict:
    preds = {k: [] for k in order}
    for k in order:
        for s in succ[k]:
            if isinstance(s, int):
                preds[s].append(k)
    return preds


def walk_back(k0: int, f: str, ins, preds, entry: int) -> tuple[set, set]:
    """(writers of flag f reached going back from k0, instructions passed on the way).
    A writer is an x86 instruction writing f (defined or undefined); 'entry' when the
    program's initial flags are reached."""
    writers, passed, seen = set(), set(), set()
    stack = list(preds[k0])
    if k0 == entry or not preds[k0]:
        writers.add("entry")
    while stack:
        k = stack.pop()
        if k in seen:
            continue
        seen.add(k)
        dfn, und = x86_write(ins[k])
        if f in dfn or f in und:
            writers.add(k)
            continue
        passed.add(k)
        if k == entry or not preds[k]:
            writers.add("entry")
        stack.extend(preds[k])
    return writers, passed


@dataclass
class Plan:
    fix: set = field(default_factory=set)          # reader lines
    mat: dict = field(default_factory=dict)        # writer line -> flags needed
    a1: dict = field(default_factory=dict)         # line -> hw-rewrites@1 rule (or "A0.lock")
    abstain: list = field(default_factory=list)


def tier_b(ins) -> str:
    """A condition Spectector does not model at all (the translation layer lists it as a
    loss): overflow on any reader, parity on cmov/set. Restating these is tier B, which
    round 5's amendment (item 9) keeps for its own amendment; hw-flags@1 abstains."""
    for x in ins:
        if x is None:
            continue
        c = RW.cc_of(x.mn)
        if c and (canon(c[1]) in ("o", "no") or (c[0] != "j" and canon(c[1]) in ("p", "np"))):
            return f"'{x.text.strip()}' reads a condition Spectector does not model (tier B)"
    return ""


def plan(text: str, lines, ins) -> Plan:
    tb = tier_b(ins)
    if tb:
        raise Abstain(tb)
    order, succ = RW.cfg(lines, ins)
    if any("?" in s for s in succ.values()):
        raise Abstain("indirect or unknown control flow")
    preds = preds_of(order, succ)
    entry = order[0] if order else None
    P = Plan()
    for k in order:
        x = ins[k]
        r = RW.rule_of(x)
        if r in ("A1.sets", "A1.jnp"):
            r = None                                  # handled as fix readers here
        if r:
            P.a1[k] = r
        elif x.prefix == "lock":
            P.a1[k] = "A0.lock"
    seed, _ = fix_seed(text, lines, ins)
    fix = set(seed)
    mat: dict[int, set] = {}
    readers = [k for k in order if _is_reader(ins[k])]
    carry = {k for k in order if _is_reader(ins[k]) and _is_reader(ins[k])[0] == "carry"}
    changed = True
    while changed:
        changed = False
        # writers feeding fix readers
        for k in sorted(fix):
            for f in reads_of(ins[k]):
                ws, _ = walk_back(k, f, ins, preds, entry)
                for w in ws:
                    if w == "entry":
                        raise Abstain(f"line {k + 1} '{ins[k].text.strip()}' can read the initial flags ({f})")
                    dfn, und = x86_write(ins[w])
                    if f in und:
                        raise Abstain(f"line {k + 1} '{ins[k].text.strip()}' reads {f}, undefined after "
                                      f"'{ins[w].text.strip()}'")
                    if f not in mat.setdefault(w, set()):
                        mat[w].add(f)
                        changed = True
        # inserted blocks clobber flags: readers whose flags flow through one are fixed too
        clobber = set(mat) | fix | carry | {k for k, r in P.a1.items() if r in A1_CLOBBER}
        for k in readers:
            if k in fix:
                continue
            cc = _is_reader(ins[k])[1]
            for f in reads_of(ins[k]):
                ws, passed = walk_back(k, f, ins, preds, entry)
                bad = bool(passed & clobber)
                for w in ws:
                    if w == "entry":
                        continue
                    if w in mat or w in fix or w in carry:
                        bad = True
                    elif P.a1.get(w) in A1_CLOBBER and cc not in a1_exact(P.a1.get(w)).get(f, set()):
                        bad = True
                if bad:
                    fix.add(k)
                    changed = True
                    break
    P.fix, P.mat = fix, {k: v for k, v in mat.items()}
    for k in carry:                                  # adc/sbb are always rewritten
        P.mat.setdefault(k, set())
    return P


# ---------------------------------------------------------------------------
# the pass
# ---------------------------------------------------------------------------
@dataclass
class Result:
    text: str
    changed: bool = False
    rules: dict = field(default_factory=dict)
    abstain: list = field(default_factory=list)
    n_ins_before: int = 0
    n_ins_after: int = 0
    window: dict = field(default_factory=dict)
    n_fix: int = 0
    n_mat: int = 0
    fix_conds: dict = field(default_factory=dict)
    residual: list = field(default_factory=list)
    version: str = COMPOSED

    def to_dict(self):
        return {"version": self.version, "changed": self.changed, "rules": self.rules,
                "abstain": self.abstain, "n_ins_before": self.n_ins_before, "n_ins_after": self.n_ins_after,
                "window": self.window, "n_fix_readers": self.n_fix, "n_materialised_writers": self.n_mat,
                "fix_conditions": self.fix_conds, "residual": self.residual}


def _count(d: dict, k: str, n: int = 1):
    d[k] = d.get(k, 0) + n


def rewrite(text: str, markers: bool = False) -> Result:
    """hw-rewrites@1 + hw-flags@1. With `markers`, every original instruction is preceded
    by a label `__rw_<k>:` (Unicorn equivalence check only)."""
    lines, ins = RW.parse(text)
    order = [k for k, x in enumerate(ins) if x is not None]
    res = Result(text=text, n_ins_before=len(order))
    try:
        P = plan(text, lines, ins)
    except Abstain as e:
        res.changed = True
        res.abstain.append(str(e))
        return res
    sites = set(P.a1) | set(P.mat) | P.fix
    if not sites:
        return res
    res.changed = True
    if RW._SCRATCH_RX.search("\n".join(lines)):
        res.abstain.append("scratch register r8-r13/r15 used by the program")
        return res
    repl: dict[int, list[str]] = {}
    for k in sorted(sites):
        x = ins[k]
        cur = RW.Ins(k, x.mn, x.ops)
        try:
            if k in P.fix and _is_reader(x)[0] != "carry":
                new = reader_code(cur)
                _count(res.rules, "F.reader." + _is_reader(x)[0])
                _count(res.fix_conds, _is_reader(x)[1])
            elif k in P.mat and P.a1.get(k) in ("A1.bt", "A1.bsf"):
                r = P.a1[k]
                new = (RW.r_bt(cur) if r == "A1.bt" else RW.r_bs(cur)) + a1_flag_post(r, P.mat[k])
                _count(res.rules, r)
                _count(res.rules, "M." + r)
            elif k in P.mat:
                new = writer_code(cur, P.mat[k])
                fam = split_mn(x.mn)[0]
                _count(res.rules, ("F.carry." if fam in ("adc", "sbb") else "M.") + fam)
                if fam in ("adc", "sbb"):
                    _count(res.fix_conds, "carry")
            else:
                r = P.a1[k]
                if r == "A0.lock":
                    new = RW.r_lock(x)
                elif r == "A1.bt":
                    new = RW.r_bt(cur)
                elif r == "A1.bsf":
                    new = RW.r_bs(cur)
                elif r == "A1.bswap":
                    new = RW.r_bswap(cur)
                elif r.startswith("A1.sext"):
                    new = RW.r_sext(cur)
                else:
                    raise Abstain(f"unexpected rule {r}")
                _count(res.rules, r)
            if x.prefix == "lock":
                _count(res.rules, "A0.lock")
        except (Abstain, RW.Abstain) as e:
            res.abstain.append(f"line {k + 1} '{x.text.strip()}': {e}")
            continue
        repl[k] = new
    res.n_fix = len(P.fix)
    res.n_mat = sum(1 for k in P.mat if split_mn(ins[k].mn)[0] not in ("adc", "sbb") or P.mat[k])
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
    _, ins2 = RW.parse(res.text)
    res.n_ins_after = sum(1 for x in ins2 if x is not None)
    res.window = RW.window(lines, ins, repl)
    if res.window.get("abstain"):
        res.abstain.append(res.window["abstain"])
    if not markers and not res.abstain:
        res.residual = residual(res.text)
        if res.residual:
            res.abstain.append("reader left inexact after the rewrite: " + "; ".join(res.residual[:3]))
    return res


def residual(text: str) -> list[str]:
    """Readers the census model still finds inexact in `text` (operand width aside)."""
    a = C.analyse(text)
    return [f"{r['ins']} ({','.join(sorted(set(r['outcomes']) - ALLOWED_AFTER))})"
            for r in a["readers"] if set(r["outcomes"]) - ALLOWED_AFTER]


def main(argv=None):
    import argparse
    import json
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="*")
    a = ap.parse_args(argv)
    for f in a.files:
        r = rewrite(open(f).read())
        print(r.text)
        print(json.dumps(r.to_dict(), indent=1))


if __name__ == "__main__":
    main()
