"""Input prologue: make Revizor's inputs secret for upstream Spectector.

Prereg amendment 2026-12-13 (PHT round 3). Upstream Spectector holds every
initial register public (`spectector_noninter.pl`, `rename_symspec`) and all
memory secret when no policy is passed. Revizor df67198 randomises the sandbox
memory, `rax rbx rcx rdx rsi rdi` and EFLAGS; `rsp`, `rbp`, `r14` are fixed
layout addresses (`rvzr/model_unicorn/model.py`, input loading).

The prologue loads each input register from its own word of a memory region
outside the program, then sets Spectector's flag state (`c1`, `c2`: the operands
of the last compare, `x86_to_muasm.pl`) from two more words with one `cmp`.
All its loads are at constant addresses, so they add the same observation to
both runs. The program after it is the translation layer's output, unchanged.
"""
from __future__ import annotations

VERSION = "revizor-inputs@1"

INPUT_REGISTERS = ("rax", "rbx", "rcx", "rdx", "rsi", "rdi")
REGION = 0x7F000000          # far from any r14-relative sandbox address Revizor uses

_FLAG_A = REGION + 8 * len(INPUT_REGISTERS)
_FLAG_B = _FLAG_A + 8


def prologue() -> str:
    lines = [".Lrevizor_inputs:",
             # flags first: cmp needs a register, which is then overwritten
             f"\tmovq\t{_FLAG_A:#x}, %rax",
             f"\tcmpq\t{_FLAG_B:#x}, %rax"]
    for i, r in enumerate(INPUT_REGISTERS):
        lines.append(f"\tmovq\t{REGION + 8 * i:#x}, %{r}")
    return "\n".join(lines) + "\n"


def wrap(program_text: str) -> str:
    """Prologue, then the program. Entry stays pc 0 (the prologue's first instruction)."""
    return prologue() + program_text
