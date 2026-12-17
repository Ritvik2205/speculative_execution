"""Degenerate-branch control for PHT round 4 (post hoc item 4).

Pre-registration amendment "2026-12-17 (second): post hoc analyses of PHT
round 4", item 4 (docs/prereg/2026-11-30-agreement-rules.md). Post hoc and
exploratory. Committed before it is run on the data, as the item requires.

For every `barrier` leak side of the injected V1 pairs whose only use of the
out-of-bounds value before the fence is a conditional jump to the next
instruction, the jump is removed and the program re-judged by Spectector with
round 4's settings. This module holds the selector and the stripper; `run`
writes the selection and the stripped programs, `judge` runs Spectector and
`report` writes the result.

Selection rule (a static taint pass over AT&T text; conservative: anything the
pass does not understand excludes the program)
----------------------------------------------------------------------------
Input: the pre-fence part of a leak side, i.e. the instructions before the
first `lfence` that follows the injected core (the core must occur exactly
once, contiguously, and an `lfence` must follow it). In the tainted victim
(gen/synth/spectector_gadgets.py, render_spec_gate_tainted) the attacker
register (`%r15`) holds `arr + x`, unclamped only on the speculative side, so
the values the speculative side reads that the architectural side does not are
exactly those loaded through it. The pass walks the pre-fence part in order and
keeps

  P  registers holding an attacker-derived pointer (starts {attacker reg});
     the destination of any instruction that reads a P register as a value
     (mov, lea, add ...) joins P;
  S  registers holding an out-of-bounds value: the destination of a load whose
     address uses a P register, and the destination of any instruction that
     reads an S register (taint propagates through register arithmetic);
  F  whether the flags depend on an out-of-bounds value: set by a
     flag-writing instruction that reads S or an out-of-bounds memory operand,
     cleared by a flag-writing instruction that reads neither (shifts and
     rotates never clear it: a zero count leaves the flags);
  escaped  whether a P register was stored to memory (push included); after
     that, every register loaded from memory not addressed through P joins P.

A 32- or 64-bit register write from untainted sources removes the register
from P and S; an 8- or 16-bit write keeps the old taint (partial write).
`xor r, r` / `sub r, r` clear the register.

The side is EXCLUDED as soon as any of these holds before the fence:
  * an S register is used in an address (base or index of a memory operand);
  * an S register (or a value read from an out-of-bounds address, e.g. via
    push of an out-of-bounds memory operand) is stored to memory;
  * a flag reader other than a degenerate jcc (setcc, cmovcc, adc, sbb, ...)
    runs while F is set;
  * a control transfer other than a degenerate jcc (jmp, call, ret, or a jcc
    whose target is not the label on the very next line);
  * an instruction the pass does not model (implicit operands, string ops,
    unknown mnemonics, unparsable operands) runs while S is non-empty, F is
    set, or the pointer has escaped, or it touches a P register;
  * an `lfence`-less side, a core not found exactly once, or no fence after it.

The side QUALIFIES iff it is not excluded, at least one out-of-bounds load
happened before the fence, and at least one degenerate jcc (a jcc whose target
label is defined on the line right after it) ran while F was set. The stripper
removes exactly those jcc lines (the label line stays).

`selector()` is applied to both the leak sequence from the pairs file and the
body of the rendered victim Spectector judged (which drops some host stack
instructions); a side qualifies only if both agree and name the same labels.

    python3 -m oracle.audit.degenerate_branch select   # selection + stripped programs
    python3 -m oracle.audit.degenerate_branch judge    # Spectector, local Docker
    python3 -m oracle.audit.degenerate_branch report
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

BUILD = ROOT / "oracle/build/gate_min/oracle/build"
OUT = ROOT / "oracle/audit/results/pht_round4_posthoc/degenerate"
FILES = ["eval/pairs/data/v2/pairs_injected2_train.jsonl",
         "eval/pairs/data/v2/pairs_injected2_val.jsonl",
         "eval/pairs/data/v2/pairs_injected2_test.jsonl",
         "eval/pairs/data/pairs_injected.jsonl"]
ROUND4_DISAGREEMENTS = ("16f40775254eeffc", "1ba3ea5e3271b578", "41cba8a48c61410d", "9d949ffead2e2d05")
IMAGE_DIGEST = "sha256:68fcf2433080958a334473bad2b004a440c6cce0935795ab01404977ab83307e"

# --------------------------------------------------------------------------- registers
_GPR = {}
for _r in ("ax", "bx", "cx", "dx"):
    _GPR.update({f"r{_r}": (f"r{_r}", 64), f"e{_r}": (f"r{_r}", 32), _r: (f"r{_r}", 16),
                 f"{_r[0]}l": (f"r{_r}", 8), f"{_r[0]}h": (f"r{_r}", 8)})
for _r in ("si", "di", "bp", "sp"):
    _GPR.update({f"r{_r}": (f"r{_r}", 64), f"e{_r}": (f"r{_r}", 32), _r: (f"r{_r}", 16),
                 f"{_r}l": (f"r{_r}", 8)})
for _n in range(8, 16):
    _GPR.update({f"r{_n}": (f"r{_n}", 64), f"r{_n}d": (f"r{_n}", 32), f"r{_n}w": (f"r{_n}", 16),
                 f"r{_n}b": (f"r{_n}", 8)})

_REG = re.compile(r"%([a-z0-9]+)")
_LABEL_DEF = re.compile(r"^(\.?[A-Za-z_][\w.$]*):$")
_JCC = {"ja", "jae", "jb", "jbe", "jc", "je", "jz", "jg", "jge", "jl", "jle", "jna", "jnae", "jnb",
        "jnbe", "jnc", "jne", "jng", "jnge", "jnl", "jnle", "jno", "jnp", "jns", "jnz", "jo", "jp",
        "jpe", "jpo", "js"}
_CC = r"(?:a|ae|b|be|c|e|z|g|ge|l|le|na|nae|nb|nbe|nc|ne|ng|nge|nl|nle|no|np|ns|nz|o|p|pe|po|s)"
_SETCC = re.compile(rf"^set{_CC}b?$")
_CMOVCC = re.compile(rf"^cmov{_CC}[qlw]?$")
_SFX = "[bwlq]?"


def _m(pat):
    return re.compile(rf"^(?:{pat}){_SFX}$")


MOV = re.compile(r"^(?:mov[bwlq]?|movabs[q]?|movz[bw][wlq]?|movs[bw][wlq]?|movslq|movzx|movsx|movsxd)$")
LEA = _m("lea")
ARITH2 = _m("add|sub|and|or|xor|adc|sbb")          # dst = dst op src, flags written
CMP = _m("cmp|test")                               # reads both, flags written
UNARY = _m("inc|dec|neg|not")                      # rw single operand (not: no flags)
SHIFT = _m("shl|sal|shr|sar|rol|ror")
BITSCAN = _m("bsf|bsr|popcnt|lzcnt|tzcnt")
PUSH, POP = _m("push"), _m("pop")
FLAG_READERS = _m("adc|sbb|rcl|rcr|pushf|lahf")
NOFX = {"nop", "nopl", "nopw", "nopq", "endbr64", "lfence", "mfence", "sfence", "pause"}
CTRL = re.compile(r"^(?:jmp[q]?|call[q]?|ret[q]?|loop\w*|jrcxz|jecxz|syscall|int\d?)$")


@dataclass
class Op:
    text: str
    mem: bool = False
    regs: list = field(default_factory=list)        # canonical regs used (address regs if mem)
    reg: tuple | None = None                        # (canonical, width) if a plain register
    imm: bool = False


def _split_ops(s: str) -> list[str]:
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


class Unsure(Exception):
    pass


def _parse_op(t: str) -> Op:
    t = t.strip().lstrip("*")
    if t.startswith("$"):
        return Op(t, imm=True)
    if "(" in t or not t.startswith("%") or re.match(r"^%[a-z]s:", t):   # segment-prefixed = memory
        m = re.match(r"^(?:%[a-z]s:)?[^()%]*(?:\(([^()]*)\))?$", t)
        if not m:
            raise Unsure(f"unparsable operand {t!r}")
        regs = []
        for r in _REG.findall(m.group(1) or ""):
            if r == "rip":
                continue
            if r not in _GPR:
                raise Unsure(f"unknown register %{r}")
            regs.append(_GPR[r][0])
        return Op(t, mem=True, regs=regs)
    r = t[1:]
    if r not in _GPR:
        raise Unsure(f"unknown register {t}")
    return Op(t, reg=_GPR[r], regs=[_GPR[r][0]])


def parse(line: str):
    """-> ('label', name) | ('insn', mnemonic, [Op]) | ('blank',)."""
    s = line.split("#")[0].strip()
    if not s:
        return ("blank",)
    m = _LABEL_DEF.match(s)
    if m:
        return ("label", m.group(1))
    parts = s.split(None, 1)
    mn = parts[0].lower()
    if mn in ("lock", "rep", "repz", "repnz", "repe", "repne"):
        raise Unsure(f"prefix {mn}")
    ops = _split_ops(parts[1]) if len(parts) > 1 else []
    return ("insn", mn, ops)


@dataclass
class Selection:
    qualifies: bool
    reason: str
    labels: list = field(default_factory=list)      # labels of the degenerate jccs to strip
    oob_loads: int = 0


class _State:
    def __init__(self, attacker: str):
        self.P = {attacker}
        self.S: set = set()
        self.F = False
        self.escaped = False
        self.oob_loads = 0

    def tainted(self):
        return bool(self.S) or self.F or self.escaped


def _write(st: _State, op: Op, from_S: bool, from_P: bool):
    if op.mem:
        return
    r, w = op.reg
    full = w >= 32
    if full:
        st.S.discard(r)
        st.P.discard(r)
    if from_S:
        st.S.add(r)
    if from_P:
        st.P.add(r)


def selector(lines: list[str], attacker: str = "r15") -> Selection:
    """Apply the rule in the module docstring to the PRE-FENCE part (`lines`
    must already end before the fence)."""
    st = _State(attacker)
    lines = [l for l in lines if parse(l)[0] != "blank"]
    labels = []
    try:
        for i, line in enumerate(lines):
            p = parse(line)
            if p[0] == "label":
                continue
            _, mn, raw = p
            if mn in NOFX:
                continue
            nxt = parse(lines[i + 1]) if i + 1 < len(lines) else ("blank",)
            if mn in _JCC:
                if len(raw) != 1 or nxt[0] != "label" or nxt[1] != raw[0].strip():
                    return Selection(False, f"control transfer: {line.strip()}", oob_loads=st.oob_loads)
                if st.F:
                    labels.append(raw[0].strip())
                continue
            if CTRL.match(mn):
                return Selection(False, f"control transfer: {line.strip()}", oob_loads=st.oob_loads)
            ops = [_parse_op(o) for o in raw]

            def addr_check():
                """Address uses; returns whether some memory operand is out-of-bounds (P-addressed)."""
                oob = False
                for o in ops:
                    if o.mem:
                        if any(r in st.S for r in o.regs):
                            raise _Excl(f"out-of-bounds value used as an address: {line.strip()}")
                        if any(r in st.P for r in o.regs):
                            oob = True
                return oob

            def reads_S(o: Op):
                return (not o.mem) and o.reg is not None and o.reg[0] in st.S

            def reads_P(o: Op):
                return (not o.mem) and o.reg is not None and o.reg[0] in st.P

            def store(src_S: bool, src_P: bool):
                if src_S:
                    raise _Excl(f"out-of-bounds value stored to memory: {line.strip()}")
                if src_P:
                    st.escaped = True

            def load_val(o: Op, oob: bool):
                """(S, P) of the value read from operand o."""
                if o.imm:
                    return False, False
                if o.mem:
                    if oob and any(r in st.P for r in o.regs):
                        st.oob_loads += 1
                        return True, False
                    return False, st.escaped
                return reads_S(o), reads_P(o)

            if _SETCC.match(mn) or _CMOVCC.match(mn) or FLAG_READERS.match(mn):
                if st.F:
                    raise _Excl(f"flags from an out-of-bounds value read by {line.strip()}")
                if any(reads_S(o) or reads_P(o) for o in ops) or any(o.mem for o in ops):
                    raise Unsure(f"unmodelled flag reader with operands: {line.strip()}")
                # setcc/cmovcc on clean flags and clean registers: write untainted
                if ops and not ops[-1].mem and ops[-1].reg:
                    if _SETCC.match(mn) or _CMOVCC.match(mn):
                        pass                                 # partial / conditional write: keep taint
                continue

            if MOV.match(mn) and len(ops) == 2:
                src, dst = ops
                oob = addr_check()
                s_S, s_P = load_val(src, oob)
                if dst.mem:
                    store(s_S, s_P)
                else:
                    _write(st, dst, s_S, s_P)
                continue
            if LEA.match(mn) and len(ops) == 2:
                src, dst = ops
                if dst.mem:
                    raise Unsure(f"lea to memory: {line.strip()}")
                s_S = any(r in st.S for r in src.regs)
                s_P = any(r in st.P for r in src.regs)
                _write(st, dst, s_S, s_P)
                continue
            if (ARITH2.match(mn) or BITSCAN.match(mn) or _m("imul").match(mn)) and len(ops) in (2, 3):
                oob = addr_check()
                if len(ops) == 3:                            # imul $imm, src, dst
                    srcs, dst, rmw = ops[:2], ops[2], False
                else:
                    srcs, dst = [ops[0]], ops[1]
                    rmw = not BITSCAN.match(mn)
                    if _m("imul").match(mn):
                        rmw = True
                zero = (_m("xor|sub").match(mn) and not ops[0].mem and not ops[1].mem
                        and ops[0].reg and ops[1].reg and ops[0].reg[0] == ops[1].reg[0])
                vals = [load_val(o, oob) for o in srcs]
                if rmw:
                    vals.append(load_val(dst, oob))
                v_S = any(v[0] for v in vals) and not zero
                v_P = any(v[1] for v in vals) and not zero
                if dst.mem:
                    store(v_S, v_P)
                else:
                    if zero:
                        st.S.discard(dst.reg[0])
                        st.P.discard(dst.reg[0])
                    else:
                        _write(st, dst, v_S, v_P)
                st.F = v_S
                continue
            if CMP.match(mn) and len(ops) == 2:
                oob = addr_check()
                st.F = any(load_val(o, oob)[0] for o in ops)
                continue
            if UNARY.match(mn) and len(ops) == 1:
                oob = addr_check()
                v_S, v_P = load_val(ops[0], oob)
                if ops[0].mem:
                    store(v_S, v_P)
                else:
                    _write(st, ops[0], v_S, v_P)
                if not _m("not").match(mn):
                    st.F = v_S
                continue
            if SHIFT.match(mn) and len(ops) in (1, 2):
                oob = addr_check()
                dst = ops[-1]
                vals = [load_val(o, oob) for o in ops]
                v_S, v_P = any(v[0] for v in vals), any(v[1] for v in vals)
                if dst.mem:
                    store(v_S, v_P)
                else:
                    _write(st, dst, v_S, v_P)
                st.F = st.F or v_S                           # a zero count keeps the old flags
                continue
            if PUSH.match(mn) and len(ops) == 1:
                oob = addr_check()
                v_S, v_P = load_val(ops[0], oob)
                store(v_S, v_P)
                continue
            if POP.match(mn) and len(ops) == 1:
                addr_check()
                if ops[0].mem:
                    raise Unsure(f"pop to memory: {line.strip()}")
                _write(st, ops[0], False, st.escaped)
                continue
            # anything else
            touches = any(o.reg and (o.reg[0] in st.P or o.reg[0] in st.S) for o in ops) or \
                any(o.mem and any(r in st.P or r in st.S for r in o.regs) for o in ops)
            if st.tainted() or touches:
                raise Unsure(f"unmodelled instruction while tainted: {line.strip()}")
    except _Excl as e:
        return Selection(False, str(e), oob_loads=st.oob_loads)
    except Unsure as e:
        return Selection(False, f"unsure: {e}", oob_loads=st.oob_loads)
    if st.oob_loads == 0:
        return Selection(False, "no out-of-bounds load before the fence")
    if not labels:
        return Selection(False, "no degenerate jcc on out-of-bounds flags", oob_loads=st.oob_loads)
    return Selection(True, "only use of the out-of-bounds value is a degenerate jcc",
                     labels=labels, oob_loads=st.oob_loads)


class _Excl(Exception):
    pass


# --------------------------------------------------------------------------- sides
def pre_fence(leak: list[str], core: list[str]) -> list[str] | None:
    """Leak-side instructions before the first lfence after the injected core."""
    norm = [l.strip() for l in leak]
    c = [l.strip() for l in core]
    hits = [i for i in range(len(norm) - len(c) + 1) if norm[i:i + len(c)] == c]
    if len(hits) != 1:
        return None
    end = hits[0] + len(c)
    for j in range(end, len(norm)):
        if norm[j] == "lfence":
            return leak[:j]
    return None


def rendered_body(text: str, copy: str = "c1") -> tuple[list[str], str] | None:
    """(body lines with `.Lc1_`/`.Lc0_` prefixes removed, attacker register) from a
    rendered tainted victim (render_spec_gate_tainted)."""
    lines = text.splitlines()
    try:
        if copy == "c1":
            start = lines.index("jae .Lgate_arch")
            stop = lines.index("jmp .Lgate_end")
        else:
            start = lines.index(".Lgate_arch:")
            stop = lines.index(".Lgate_end:")
    except ValueError:
        return None
    seg = lines[start + 1:stop]
    att = None
    for k, l in enumerate(seg):
        m = re.match(r"^leaq \(%r14,%rdi\), %(\w+)$", l)
        if m:
            att = m.group(1)
        if l == "xorq %r14, %r14":
            body = seg[k + 1:]
            return [b.replace(f".L{copy}_", ".L") for b in body], (att or "")
    return None


def strip(text: str, labels: list[str]) -> str:
    """Remove from a rendered victim exactly the jcc that jumps to each label in
    `labels` from the line right before the label's definition, in both body
    copies (.Lc1_ speculative side, .Lc0_ architectural side). The label stays.
    Raises if a jcc is not where it should be."""
    lines = text.split("\n")
    drop = set()
    for lab in labels:
        assert lab.startswith(".L"), lab
        for cp in ("c1", "c0"):
            pl = f".L{cp}_" + lab[2:]
            defs = [i for i, l in enumerate(lines) if l.strip() == pl + ":"]
            if len(defs) != 1:
                raise ValueError(f"label {pl} defined {len(defs)} times")
            j = defs[0] - 1
            p = parse(lines[j])
            if not (p[0] == "insn" and p[1] in _JCC and [o.strip() for o in p[2]] == [pl]):
                raise ValueError(f"no jcc to {pl} right before its definition: {lines[j]!r}")
            drop.add(j)
    return "\n".join(l for i, l in enumerate(lines) if i not in drop)


def select_side(leak: list[str], core: list[str], rendered: str | None) -> Selection:
    pf = pre_fence(leak, core)
    if pf is None:
        return Selection(False, "core not found once, or no fence after it")
    rb = rendered_body(rendered) if rendered else None
    if rb is None:
        return Selection(False, "no rendered victim")
    body, att = rb
    a = selector(pf, attacker=att or "r15")
    if not a.qualifies:
        return a
    try:
        f = [l.strip() for l in body].index("lfence")
    except ValueError:
        return Selection(False, "rendered body has no lfence")
    b = selector(body[:f], attacker=att or "r15")
    if not b.qualifies:
        return Selection(False, f"rendered body: {b.reason}")
    if a.labels != b.labels:
        return Selection(False, f"labels differ: pairs {a.labels} vs rendered {b.labels}")
    return a


# --------------------------------------------------------------------------- driver
def _key(seq):
    from oracle.audit.sources import key
    return key(seq)


def cmd_select(a):
    out = Path(a.out)
    (out / "programs").mkdir(parents=True, exist_ok=True)
    rows, n_barrier, n_regex = [], 0, 0
    for f in FILES:
        for line in open(ROOT / f):
            r = json.loads(line)
            if r["cls"] != "SPECTRE_V1" or not r["kind"].endswith("barrier"):
                continue
            n_barrier += 1
            leak = r["leak"] if isinstance(r["leak"], list) else eval(r["leak"])
            k = _key(leak)
            fi = leak.index("lfence") if "lfence" in leak else len(leak)
            regex = any(re.match(r"j\w+\s+(\S+)", leak[j]) and leak[j + 1].strip() ==
                        re.match(r"j\w+\s+(\S+)", leak[j]).group(1) + ":" for j in range(fi - 1))
            n_regex += regex
            t7, t11 = BUILD / f"p2_V1t7_{k[:16]}.s", BUILD / f"p2_V1t11_{k[:16]}.s"
            rendered = t7.read_text() if t7.exists() else None
            sel = select_side(leak, r.get("core") or [], rendered)
            row = {"pair_id": r["pair_id"], "file": Path(f).name, "key": k, "regex_screen": bool(regex),
                   "qualifies": sel.qualifies, "reason": sel.reason, "labels": sel.labels,
                   "oob_loads": sel.oob_loads}
            if sel.qualifies:
                for v, src in (("t7", t7), ("t11", t11)):
                    if not src.exists():
                        row["qualifies"], row["reason"] = False, f"no stored {v} program"
                        break
                    conf = src.with_suffix(".conf")
                    if not conf.exists():
                        row["qualifies"], row["reason"] = False, f"no stored {v} conf"
                        break
                    stem = f"p2_V1{v}_{k[:16]}"
                    (out / "programs" / f"{stem}_strip.s").write_text(strip(src.read_text(), sel.labels))
            rows.append(row)
    with open(out / "selection.jsonl", "w") as fh:
        for row in rows:
            fh.write(json.dumps(row) + "\n")
    sel = [r for r in rows if r["qualifies"]]
    (out / "selected_keys.txt").write_text("\n".join(r["key"] for r in sel) + "\n")
    print(f"barrier leak sides {n_barrier}; regex screen {n_regex}; selected {len(sel)} "
          f"({sum(r['regex_screen'] for r in sel)} of them in the screen)")


def cmd_judge(a):
    """Run Spectector (pinned upstream image, round 4 command) on every selected
    program: stripped and original, t7 and t11, `--runs` times, in local Docker."""
    import subprocess
    out = Path(a.out)
    work = Path(a.work).resolve()
    work.mkdir(parents=True, exist_ok=True)
    sel = [json.loads(l) for l in open(out / "selection.jsonl")]
    sel = [r for r in sel if r["qualifies"]]
    if a.keys_file:
        want = {l.strip()[:16] for l in open(a.keys_file) if l.strip()}
        sel = [r for r in sel if r["key"][:16] in want]
    stems = []
    for r in sel:
        for v in a.victims.split(","):
            stem = f"p2_V1{v}_{r['key'][:16]}"
            conf = (BUILD / f"{stem}.conf").read_text()
            for variant, text in (("orig", (BUILD / f"{stem}.s").read_text()),
                                  ("strip", (out / "programs" / f"{stem}_strip.s").read_text())):
                if variant not in a.variants.split(","):
                    continue
                for run in range(1, a.runs + 1):
                    sid = f"{stem}_{variant}_r{run}"
                    if (work / f"{sid}.rc").exists():
                        continue
                    (work / f"{sid}.s").write_text(text)
                    (work / f"{sid}.conf").write_text(conf)
                    stems.append(sid)
    (work / "todo.txt").write_text("\n".join(stems) + ("\n" if stems else ""))
    print(f"{len(stems)} runs to do in {work}")
    if not stems:
        return
    # One container per program (a container that dies takes only its own run
    # with it); the in-container command is round 4's: timeout -s KILL 300
    # run-spectector X.s -a noninter --conf-file X.conf --stats X.json.
    from concurrent.futures import ThreadPoolExecutor
    image = f"specdiscover-spectector@{IMAGE_DIGEST}"

    def one(sid):
        inner = (f"cd /work && rm -f {sid}.json; timeout -s KILL {a.timeout} run-spectector {sid}.s "
                 f"-a noninter --conf-file {sid}.conf --stats {sid}.json > {sid}.out 2>&1; "
                 f"echo $? > {sid}.rc")
        cmd = ["docker", "run", "--rm", "--platform=linux/amd64", "-v", f"{work}:/work", image,
               "bash", "-c", inner]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if not (work / f"{sid}.rc").exists():
            (work / f"{sid}.container_error").write_text(f"docker exit {r.returncode}\n{r.stderr[-2000:]}")
        return sid

    done = 0
    with ThreadPoolExecutor(a.parallel) as ex:
        for _ in ex.map(one, stems):
            done += 1
            if done % 20 == 0 or done == len(stems):
                print(f"{done}/{len(stems)}", flush=True)


def _verdicts(work: Path, k16: str):
    """{(victim, variant): [(run, verdict, status, seconds), ...]} for every finished run."""
    from oracle.audit.spectector_rerun import judge_files
    out = {}
    for rc in sorted(work.glob(f"p2_V1t*_{k16}_*_r*.rc")):
        sid = rc.name[:-3]
        m = re.match(rf"p2_V1(t7|t11)_{k16}_(orig|strip)_r(\d+)$", sid)
        j = judge_files(work / f"{sid}.json", work / f"{sid}.out", rc, work / f"{sid}.s")
        secs = None
        try:
            secs = round(json.loads((work / f"{sid}.json").read_text().rstrip().rstrip(","))["total_time"] / 1000, 1)
        except Exception:
            pass
        out.setdefault((m.group(1), m.group(2)), []).append((int(m.group(3)), j.verdict, j.status, secs))
    return out


def side(t7_runs, t11_runs):
    """Leak-side verdict per run (eval/pairs/build.py label rule via side_verdict);
    split between runs -> flaky."""
    from oracle.audit.spectector_rerun import side_verdict
    per = []
    for run, v7, _, _ in sorted(t7_runs or []):
        v11 = next((v for r, v, _, _ in (t11_runs or []) if r == run), None)
        if v7 == "leak" and v11 is None:
            per.append("incomplete")
        else:
            per.append(side_verdict(v7, v11, "leak")[0])
    if not per:
        return "incomplete", per
    return (per[0] if len(set(per)) == 1 else "flaky"), per


def cmd_report(a):
    out, work = Path(a.out), Path(a.work).resolve()
    rows = [json.loads(l) for l in open(out / "selection.jsonl")]
    sel = [r for r in rows if r["qualifies"]]
    r4 = {}
    for l in open(ROOT / "oracle/audit/inputs/spectector_round3.jsonl"):
        x = json.loads(l)
        if x.get("side") == "leak":
            r4[x["key"]] = x["verdict"]
    res = []
    for r in sel:
        k16 = r["key"][:16]
        v = _verdicts(work, k16)
        o_side, o_runs = side(v.get(("t7", "orig")), v.get(("t11", "orig")))
        s_side, s_runs = side(v.get(("t7", "strip")), v.get(("t11", "strip")))
        res.append({"pair_id": r["pair_id"], "key": r["key"], "labels": r["labels"],
                    "round4_spectector": r4.get(r["key"]),
                    "original_t7": [x[1] for x in sorted(v.get(("t7", "orig"), []))],
                    "original_t7_status": [x[2] for x in sorted(v.get(("t7", "orig"), []))],
                    "stripped_t7": [x[1] for x in sorted(v.get(("t7", "strip"), []))],
                    "stripped_t7_status": [x[2] for x in sorted(v.get(("t7", "strip"), []))],
                    "stripped_t11": [x[1] for x in sorted(v.get(("t11", "strip"), []))],
                    "stripped_side": s_side, "stripped_side_runs": s_runs,
                    "seconds": {f"{k[0]}_{k[1]}": [x[3] for x in sorted(vv)] for k, vv in v.items()},
                    "label_error": r4.get(r["key"]) == "model_leak" and s_side == "safe",
                    "round4_disagreement": k16 in ROUND4_DISAGREEMENTS})
    with open(out / "verdicts.jsonl", "w") as fh:
        for x in res:
            fh.write(json.dumps(x) + "\n")
    import collections
    print(collections.Counter((x["round4_spectector"], tuple(x["original_t7"]), x["stripped_side"]) for x in res))

def main(argv=None):
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name in ("select", "judge", "report"):
        p = sp.add_parser(name)
        p.add_argument("--out", default=str(OUT))
        p.add_argument("--work", default=str(ROOT / "oracle/build/degenerate_branch"))
        p.add_argument("--runs", type=int, default=2)
        p.add_argument("--timeout", type=int, default=300)
        p.add_argument("--parallel", type=int, default=6)
        p.add_argument("--victims", default="t7,t11")
        p.add_argument("--variants", default="orig,strip")
        p.add_argument("--keys-file")
    a = ap.parse_args(argv)
    {"select": cmd_select, "judge": cmd_judge, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    main()
