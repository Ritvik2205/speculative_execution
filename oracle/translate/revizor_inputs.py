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


def gate(timeout: int = 300) -> bool:
    """Run every probe with and without the prologue; True if all 'with' verdicts match.

    Writes oracle/translate/results/revizor_inputs_gate.jsonl.
        python3 -m oracle.translate.revizor_inputs
    """
    import json
    from pathlib import Path
    from oracle.translate.spectector_run import Sample, run_batch
    root = Path(__file__).resolve().parent
    pdir = root / "probes" / "revizor_inputs"
    expected = {k: v for k, v in json.loads((pdir / "expected.json").read_text()).items()
                if not k.startswith("_")}
    samples = []
    for name in sorted(expected):
        text = (pdir / f"{name}.s").read_text()
        samples.append(Sample(f"{name}__without", text, None, "SPECTRE_V1"))
        samples.append(Sample(f"{name}__with", text, None, "SPECTRE_V1", prologue=prologue()))
    res = {r.sample_id: r for r in run_batch(samples, None, timeout=timeout, batch="revizor_inputs_gate")}
    ok = True
    out = root / "results" / "revizor_inputs_gate.jsonl"
    with out.open("w") as f:
        for name, exp in sorted(expected.items()):
            for mode in ("with", "without"):
                r = res[f"{name}__{mode}"]
                match = r.verdict == exp[mode]
                if mode == "with" and not match:
                    ok = False
                f.write(json.dumps({"probe": name, "prologue": mode == "with", "expected": exp[mode],
                                    "verdict": r.verdict, "match": match, "reasons": r.reasons,
                                    "prologue_version": VERSION,
                                    "verifier_version": r.verifier_version}) + "\n")
                print(f"{name:22s} {mode:8s} expected {exp[mode]:5s} got {r.verdict}")
    print("GATE", "PASSED" if ok else "FAILED")
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if gate() else 1)
