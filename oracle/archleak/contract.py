"""Architectural-leak (broken) check for whole programs on the victim(x) contract.

Same method as oracle/archleak/tainted.py (Unicorn, no predictor, no
speculation, no cache; plant K secrets that differ in every byte, diff the
pc and memory-access trace of every input), for programs that are not our
rendered victims: Kocher's examples as compiled for the Spectector paper and
FastSpec's released gadgets. Both follow Kocher's contract:

    victim(x)    entry symbol, x in %rdi
    array1_size  -> sz        (16)
    array1       -> arr       (16 public bytes, all zero)
    secret       -> the 32 bytes directly after array1

Everything outside the .text section is dropped before assembling, so the
program's own data definitions (array1, array2, temp, ...) become undefined
symbols and are pinned like any other symbol: array1/array1_size to the
contract cells, the rest to zero-filled public cells. A program whose code
then still needs a relocation (e.g. a jump table in .rodata) is unrunnable.

Ticket "Audit of assumed and unsourced rows"
(.scratch/label-verification-replan/issues/14-unsourced-rows-audit.md).
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

from oracle.archleak import tainted as T

ALIASES = {"array1": "arr", "array1_size": "sz"}
_SECTION = re.compile(r"^\s*\.(section|data|bss|rodata|text)\b(.*)$")
_DATA_DIRECTIVES = re.compile(r"^\s*\.(comm|lcomm)\b")
# .cfi_* emits .eh_frame relocations; .globl makes the assembler leave calls between
# functions of the same file as PLT32 relocations. Neither changes the .text bytes.
_DROP = re.compile(r"^\s*\.(cfi_\w+|globl|global)\b")


def text_only(src: str) -> str:
    """Keep the lines that belong to .text (the default section) only."""
    keep, out = True, []
    for line in src.splitlines():
        m = _SECTION.match(line)
        if m:
            kind, rest = m.group(1), m.group(2).strip()
            if kind == "text":
                keep = True
            elif kind == "section":
                name = rest.split(",")[0].strip().strip('"')
                keep = name == ".text" or name.startswith(".text.")
            else:
                keep = False
            continue
        if _DATA_DIRECTIVES.match(line) or _DROP.match(line):
            continue
        if keep:
            out.append(line)
    return "\n".join(out) + "\n"


def alias(src: str) -> str:
    for a, b in ALIASES.items():
        src = re.sub(rf"(?<![\w.]){re.escape(a)}(?![\w.$])", b, src)
    return src


def entry_offset(src: str, entry: str) -> int | None:
    """Offset of `entry` in the flat .text bytes T.assemble would produce."""
    text = T._RIPSYM.sub(lambda m: m.group(1) if not m.group(1).startswith(".L") else m.group(0), src)
    with tempfile.TemporaryDirectory() as d:
        s, o = Path(d, "g.s"), Path(d, "g.o")
        s.write_text(text)
        if T._run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)]).returncode:
            return None
        nm = T._run([f"{T.LLVM}/llvm-nm", "--defined-only", str(o)]).stdout
    for line in nm.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[2] == entry and parts[1].lower() == "t":
            return int(parts[0], 16)
    return None


def run_at(code: bytes, off: int, secret: bytes, x: int) -> tuple:
    """T.run, starting at CODE + off instead of CODE."""
    uc = T._paged()
    uc.mem_write(T.CODE, code)
    uc.mem_write(T.HALT, b"\xf4")
    uc.mem_write(T.SZ, T.A1_SIZE.to_bytes(8, "little"))
    uc.mem_write(T.ARR, T.ARR_BYTES)
    uc.mem_write(T.SECRET, secret)
    rsp = T.STACK - 0x100
    uc.mem_write(rsp, T.HALT.to_bytes(8, "little"))
    uc.reg_write(T.UC_X86_REG_RSP, rsp)
    uc.reg_write(T.UC_X86_REG_RDI, x)
    trace: list = []
    uc.hook_add(T.UC_HOOK_CODE, lambda u, a, s, _: trace.append(("pc", a)))
    uc.hook_add(T.UC_HOOK_MEM_READ, lambda u, k, a, s, v, _: trace.append(("r", a, s)))
    uc.hook_add(T.UC_HOOK_MEM_WRITE, lambda u, k, a, s, v, _: trace.append(("w", a, s)))
    try:
        uc.emu_start(T.CODE + off, T.HALT, count=10_000)
    except T.UcError as e:
        return ("fault", str(e), tuple(trace))
    return tuple(trace)


def check_program(src: str, entry: str, k: int = 4) -> dict:
    text = alias(text_only(src))
    off = entry_offset(text, entry)
    if off is None:
        return {"verdict": "unrunnable", "reasons": [f"entry {entry} not found in .text (or .text does not assemble)"],
                "secret_dependent_inputs": [], "faulting_inputs": 0}
    code, err = T.assemble(text)
    if code is None:
        return {"verdict": "unrunnable", "reasons": [err], "secret_dependent_inputs": [], "faulting_inputs": 0}
    sec = T.secrets(k)
    dep, faults = [], 0
    for x in T.INPUTS:
        traces = [run_at(code, off, s, x) for s in sec]
        faults += any(t and t[0] == "fault" for t in traces)
        if len(set(traces)) > 1:
            dep.append(x)
    if faults == len(T.INPUTS):
        v, why = "unrunnable", [f"every one of {len(T.INPUTS)} inputs faults"]
    elif dep:
        v, why = "broken", [f"{len(dep)} inputs depend on the secret without speculation (x = {dep[:6]})"]
    else:
        v, why = "not_broken", [f"no input depends on the secret ({faults} of {len(T.INPUTS)} fault)"]
    return {"verdict": v, "reasons": why, "secret_dependent_inputs": dep, "faulting_inputs": faults}


def version() -> str:
    import unicorn
    return "archleak-contract@2 (unicorn %s)" % unicorn.__version__
