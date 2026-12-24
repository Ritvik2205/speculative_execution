"""One text form for every v58 row: printed by llvm-mc, labels kept and renumbered, symbols renumbered."""
from __future__ import annotations

import re
import subprocess

from oracle.archleak import tainted as T

_LABEL = re.compile(r"^\s*([A-Za-z_.$][\w.$]*|\d+):")
_SYM = re.compile(r"(?<![%\w.$@])([A-Za-z_.][\w.$]*)(@\w+)?")
_SEP = "ROW_SEPARATOR_"
JUMP = re.compile(r"^\s*(?:notrack\s+)?(j[a-z]+)\s+(\S+)$")


def _print(rows: list[list[str]], intel: bool) -> list[list[str] | None]:
    """Each row through llvm-mc's printer; None = does not assemble. One bad row is found by halving."""
    if not rows:
        return []
    # numeric labels cannot be printed back unambiguously: such rows are renamed by the caller
    src = [".text"]
    for i, r in enumerate(rows):
        names = {m.group(1) for l in r if (m := _LABEL.match(l))}
        pre = lambda m, i=i, names=names: f"R{i}_{m.group(1).lstrip('.')}{m.group(2) or ''}" if m.group(1) in names else m.group(0)
        src.append(f"{_SEP}{i}:")
        for l in r:
            m = _LABEL.match(l)
            src += [f"R{i}_{m.group(1).lstrip('.')}:"] if m else ["\t" + _SYM.sub(pre, l.strip())]
    src.append(f"{_SEP}{len(rows)}:")
    p = subprocess.run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", *(["-x86-asm-syntax=intel"] if intel else []),
                        "-output-asm-variant=0"], input="\n".join(src) + "\n", capture_output=True, text=True)
    if p.returncode:
        if len(rows) == 1:
            return [None]
        h = len(rows) // 2
        return _print(rows[:h], intel) + _print(rows[h:], intel)
    out: list[list[str]] = []
    for l in p.stdout.splitlines():
        l = l.split("#", 1)[0].rstrip()
        s = l.strip()
        if s.startswith(_SEP):
            out.append([])
        elif s and out and (s.endswith(":") or not s.startswith(".")):
            out[-1].append(s if s.endswith(":") else "\t" + s)
    return out[:-1]


_PREFIX = re.compile(r"^((?:(?:lock|rep|repe|repne|repz|repnz|notrack|bnd|data16)\s+)+)")


def _split(line: str) -> tuple[str, str]:
    """(mnemonic with its prefixes, operands)."""
    s = line.strip()
    m = _PREFIX.match(s)
    pre = " ".join(m.group(1).split()) + " " if m else ""
    op, _, rest = s[m.end() if m else 0:].partition("\t")
    return pre + op, rest.strip()


def canonical(lines: list[str]) -> list[str]:
    """Labels .L0.. and external symbols sym0.., in order of appearance; labels nothing jumps to are dropped."""
    labels = {l[:-1] for l in lines if l.endswith(":")}
    used = {m.group(1) for l in lines if not l.endswith(":") for m in _SYM.finditer(_split(l)[1])}
    new: dict[str, str] = {}
    count = {".L": 0, "sym": 0}

    def name(s: str) -> str:
        if s not in new:
            k = ".L" if s in labels else "sym"
            new[s] = f"{k}{count[k]}"
            count[k] += 1
        return new[s]

    out = []
    for l in lines:
        if l.endswith(":"):
            if l[:-1] in used:
                out.append(name(l[:-1]) + ":")
            continue
        op, rest = _split(l)
        out.append("\t" + op + ("\t" + _SYM.sub(lambda m: name(m.group(1)), rest) if rest else ""))
    return out


def normalise(rows: list[list[str]], intel: bool = False, batch: int = 200) -> list[list[str] | None]:
    out = []
    for i in range(0, len(rows), batch):
        out += [None if r is None else canonical(r) for r in _print(rows[i:i + batch], intel)]
    return out


def unresolved(lines: list[str]) -> list[str]:
    """Direct jumps whose target is not a label of the row."""
    labels = {l[:-1] for l in lines if l.endswith(":")}
    return [l for l in lines if (m := JUMP.match(l)) and "*" not in m.group(2) and m.group(2) not in labels]
