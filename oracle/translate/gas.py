"""AT&T (GAS) text -> text Spectector's parser reads the same way the
assembler does.

Spectector's translator (muasm_translator) misreads or rejects several things
GAS accepts (docs/research/2026-11-18-verifier-internals.md, branch
research/verifier-internals):

  * `jcc .+N` / `jcc .-N`: `.` parses as an identifier, the target becomes the
    undeclared term `'.'+N`, and executing it raises a type error. This is the
    crash behind "613/662 unadjudicated" V2 bodies.
  * numeric local labels (`1:`, `jne 1f`): not read.
  * `/* ... */` comments: not read.
  * condition-code aliases (`jz`, `jnz`, `jc`, `cmovz`, `setz`, ...): missing
    from its table, so unsupported; `setc` is in the table with the wrong
    condition (signed >, not carry).

`normalize` rewrites each of these into a spelling Spectector reads correctly,
and nothing else. Every rewrite keeps the machine code: `check_fidelity`
assembles the input and the output and requires identical .text bytes and
relocations. A sample whose rewrite changes the bytes, or that needs a
rewrite this module cannot make, is reported as a loss and its verdict must
not count.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from oracle.translate import asm as _asm

# Alias -> the spelling Spectector's table has with the right condition. Each
# pair is the same opcode (Intel SDM Jcc/CMOVcc/SETcc tables), so the bytes do
# not change; check_fidelity proves it per sample.
_CC_ALIASES = {
    "z": "e", "nz": "ne", "c": "b", "nae": "b", "nc": "ae", "na": "be",
    "nbe": "a", "nge": "l", "nl": "ge", "ng": "le", "nle": "g", "pe": "p",
}
# Canonical condition codes Spectector models, per family (x86_table.pl,
# spectector@839bec7d). Anything else in the family is unsupported.
_SUPPORTED_CC = {
    "j": {"p", "s", "ns", "l", "le", "e", "ne", "a", "ae", "nb", "b", "be", "g", "ge"},
    "cmov": {"s", "ns", "a", "ae", "nb", "b", "be", "e", "ne", "l", "le", "g", "ge"},
    # setc is in the table but mapped to signed >; it is rewritten to setb.
    "set": {"l", "a", "ae", "g", "ge", "le", "b", "nb", "be", "e", "ne"},
}
_FIXUP = {"setc": "setb", "setnc": "setae"}

_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_NUM_LABEL_DEF = re.compile(r"^(\s*)(\d+):")
_NUM_LABEL_REF = re.compile(r"(?<![\w.$])(\d+)([fb])\b")
_SELF_REL = re.compile(r"^(\s*)(j[a-z]+|jmp|call)(\s+)\.\s*([+-])\s*(0x[0-9a-fA-F]+|\d+)\s*$")
_LABEL_ONLY = re.compile(r"^\s*[\w.$]+:\s*$")
_LABEL_PREFIX = re.compile(r"^(\s*[\w.$]+:)\s*(\S.*)$")

# Instructions Spectector cannot model whatever the spelling: a loss, flagged
# here so a sample is not sent to a verifier that will skip or halt on it.
_UNMODELLED = re.compile(
    r"^(clflush\w*|notrack|cpuid|j(o|no|np|po|cxz|ecxz|rcxz)|"
    r"set(o|no|p|np|po|pe|s|ns)|cmov(o|no|p|np|po|pe))$")
# endbr is unsupported upstream; the combined fork reads it (as `endbr`).
_UPSTREAM_ONLY = re.compile(r"^endbr(32|64)$")
_MEM_INDIRECT = re.compile(r"^(call|jmp)[qlw]?\s+\*[^%]")
# Sub-registers the translator leaves unmapped (x86_table/x86_to_muasm).
_UNMAPPED_REG = re.compile(r"%(ah|bh|ch|dh|r(?:8|9|1[0-5])w)\b")


@dataclass
class NormResult:
    text: str
    changes: list[str] = field(default_factory=list)
    losses: list[str] = field(default_factory=list)
    fidelity: str = "unchecked"   # identical | changed | unassemblable | unchecked
    error: str = ""

    @property
    def lossless(self) -> bool:
        return not self.losses and self.fidelity == "identical"


def _split_comment(line: str) -> tuple[str, str]:
    i = line.find("#")
    return (line, "") if i < 0 else (line[:i], line[i:])


def _instr_lines(lines):
    """Indices of lines that hold an instruction (not label/directive/blank)."""
    out = []
    for i, ln in enumerate(lines):
        code = _LABEL_PREFIX.sub(r"\2", ln).strip() if not _LABEL_ONLY.match(ln) else ""
        if code and not code.startswith("."):
            out.append(i)
    return out


def _mnemonic(code: str) -> str:
    code = _LABEL_PREFIX.sub(r"\2", code).strip()
    return code.split(None, 1)[0].lower() if code else ""


def _rewrite_alias(mn: str) -> str | None:
    if mn in _FIXUP:
        return _FIXUP[mn]
    for fam in ("cmov", "set", "j"):
        if mn.startswith(fam) and not mn.startswith("jmp"):
            cc = mn[len(fam):]
            if cc in _CC_ALIASES and _CC_ALIASES[cc] in _SUPPORTED_CC[fam]:
                return fam + _CC_ALIASES[cc]
            return None
    return None


def _strip_comments(text: str, res: NormResult) -> list[str]:
    if _BLOCK_COMMENT.search(text):
        res.changes.append("removed /* */ comments")
        text = _BLOCK_COMMENT.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    out = []
    for ln in text.splitlines():
        code, com = _split_comment(ln)
        if com and code.strip() and "removed trailing # comments" not in res.changes:
            res.changes.append("removed trailing # comments")
        out.append(code.rstrip() if com else ln.rstrip())
    return out


def _rename_numeric_labels(lines: list[str], res: NormResult) -> list[str]:
    defs = [(i, m.group(2)) for i, ln in enumerate(lines) if (m := _NUM_LABEL_DEF.match(ln))]
    if not defs:
        return lines
    name = {i: f".Ltr_num{n}_{k}" for k, (i, n) in enumerate(defs)}
    out = list(lines)
    for i, ln in enumerate(lines):
        m = _NUM_LABEL_DEF.match(ln)
        if m:
            ln = m.group(1) + name[i] + ":" + ln[m.end():]

        def ref(mm, i=i):
            n, d = mm.group(1), mm.group(2)
            if d == "b":
                cands = [j for j, nn in defs if nn == n and j <= i]
                j = cands[-1] if cands else None
            else:
                cands = [j for j, nn in defs if nn == n and j > i]
                j = cands[0] if cands else None
            if j is None:
                res.losses.append(f"numeric label {n}{d} has no definition")
                return mm.group(0)
            return name[j]

        code = _LABEL_PREFIX.sub(r"\2", ln) if _LABEL_PREFIX.match(ln) else ln
        if _mnemonic(code).startswith(("j", "call", "loop")):
            head = ln[: len(ln) - len(code)]
            ln = head + _NUM_LABEL_REF.sub(ref, code)
        out[i] = ln
    res.changes.append(f"renamed {len(defs)} numeric local label(s)")
    return out


def _rewrite_mnemonics(lines: list[str], res: NormResult) -> list[str]:
    out = []
    n = 0
    for ln in lines:
        m = re.match(r"^(\s*(?:[\w.$]+:\s*)?)([A-Za-z][\w.]*)(.*)$", ln)
        if m and not m.group(2).startswith("."):
            mn = m.group(2).lower()
            new = _rewrite_alias(mn)
            if new and new != mn:
                ln = m.group(1) + new + m.group(3)
                n += 1
        out.append(ln)
    if n:
        res.changes.append(f"rewrote {n} condition-code alias(es)")
    return out


def _resolve_self_relative(lines: list[str], res: NormResult) -> list[str]:
    hits = [i for i, ln in enumerate(lines) if _SELF_REL.match(ln)]
    if not hits:
        return lines
    instr = _instr_lines(lines)
    probe = list(lines)
    for k, i in enumerate(instr):
        probe[i] = f"__trp_{k}: " + lines[i].lstrip()
    probe.append("__trp_end:")
    a = _asm.assemble("\n".join(probe))
    if not a.ok:
        res.losses.append(f"cannot resolve self-relative branch: probe does not assemble ({a.error})")
        return lines
    off = {i: a.symbols[f"__trp_{k}"] for k, i in enumerate(instr)}
    end = a.symbols["__trp_end"]
    at = {v: i for i, v in off.items()}
    new_labels: dict[int, str] = {}
    out = list(lines)
    for k, i in enumerate(hits):
        m = _SELF_REL.match(lines[i])
        delta = int(m.group(5), 0) * (1 if m.group(4) == "+" else -1)
        target = off[i] + delta
        if target == end:
            j = len(lines)
        elif target in at:
            j = at[target]
        else:
            res.losses.append(f"line {i + 1}: '{lines[i].strip()}' targets offset {target}, "
                              f"inside an instruction")
            continue
        lab = new_labels.setdefault(j, f".Ltr_rel_{len(new_labels)}")
        out[i] = f"{m.group(1)}{m.group(2)}{m.group(3)}{lab}"
    for j in sorted(new_labels, reverse=True):
        out.insert(j, f"{new_labels[j]}:")
    if new_labels:
        res.changes.append(f"resolved {len(hits)} self-relative branch target(s)")
    return out


def _flag_unmodelled(lines: list[str], res: NormResult, target: str) -> None:
    seen = set()
    for i in _instr_lines(lines):
        code = _LABEL_PREFIX.sub(r"\2", lines[i]).strip()
        mn = _mnemonic(code)
        if _UNMODELLED.match(mn) or (mn.startswith(("j", "cmov", "set"))
                                     and not mn.startswith("jmp") and _cc_unsupported(mn)):
            seen.add(mn)
        if target == "upstream" and _UPSTREAM_ONLY.match(mn):
            seen.add(mn)
        if _MEM_INDIRECT.match(code):
            seen.add("memory-indirect " + mn)
        for r in _UNMAPPED_REG.findall(code):
            seen.add("register %" + r)
    for mn in sorted(seen):
        res.losses.append(f"Spectector does not model '{mn}'")


def _cc_unsupported(mn: str) -> bool:
    for fam in ("cmov", "set", "j"):
        if mn.startswith(fam):
            cc = re.sub(r"[wlq]$", "", mn[len(fam):]) if fam == "cmov" else mn[len(fam):]
            return cc not in _SUPPORTED_CC[fam] and mn[len(fam):] not in _SUPPORTED_CC[fam]
    return False


def normalize(text: str, check: bool = True, target: str = "upstream") -> NormResult:
    """Rewrite AT&T `text` for Spectector. `target` is "upstream" or
    "combined" (the Spectector-Combined fork). With `check`, assemble input
    and output and record whether the machine code is identical."""
    res = NormResult(text="")
    lines = _strip_comments(text, res)
    lines = _rename_numeric_labels(lines, res)
    lines = _rewrite_mnemonics(lines, res)
    lines = _resolve_self_relative(lines, res)
    _flag_unmodelled(lines, res, target)
    res.text = "\n".join(lines) + "\n"
    if check:
        check_fidelity(text, res)
    return res


def check_fidelity(original: str, res: NormResult) -> NormResult:
    a = _asm.assemble(original)
    if not a.ok:
        res.fidelity, res.error = "unassemblable", a.error
        return res
    b = _asm.assemble(res.text)
    if not b.ok:
        res.fidelity, res.error = "changed", "rewrite does not assemble: " + b.error
    elif _asm.same_program(a, b):
        res.fidelity = "identical"
    else:
        res.fidelity = "changed"
    return res
