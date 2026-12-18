"""Binsec/Haunted output -> our verdict vocabulary (GLOSSARY.md), per the verdict mapping
(.scratch/label-verification-replan/issues/04-verdict-mapping.md, answer points 1, 3 and 7).

One Haunted run returns an exit code (src/relse/relse_stats.ml, pinned commit 2508b22):
  0 Secure    no violation AND every limit counter is zero (max depth, max paths, syscalls,
              solver timeout/unknown, enum limit, global timeout, interrupt, out of memory)
  7 Insecure  at least one violation
  8 Unknown   no violation, some limit was hit
Anything else (an OCaml exception, e.g. an instruction the decoder marks unsupported; a missing
solver, which the benchmark README says "crash[es] silently") is not a verdict.

Per run:
  Insecure -> model_leak; Unknown -> abstain; other exit -> unrunnable;
  Secure   -> safe only if the run provably completed: the printed status agrees with the exit
              code, the memory file was read, and no silent-skip warning was printed
              (dynamic-jump targets dropped, relse.ml 678-683). Otherwise abstain.

Per sample (speculation-on run + speculation-off run):
  speculation-off Insecure                      -> broken (overrides everything)
  speculation-on  Insecure, speculation-off Secure -> model_leak
  speculation-on  Insecure, speculation-off not decided -> abstain (a sequential leak cannot be
                                                   told apart: Haunted checks speculative
                                                   constant time, which also flags sequential leaks)
  speculation-on  safe                          -> safe
  otherwise                                     -> the speculation-on run's verdict
"""
from __future__ import annotations

import re

EXIT = {0: "Secure", 7: "Insecure", 8: "Unknown"}

# Warnings after which a Secure verdict is not a completed exploration.
SILENT_SKIP = [
    (re.compile(r"could have led to\s+invalid address", re.S), "dynamic-jump target dropped (relse.ml 678-683)"),
    (re.compile(r"Cannot find sse configuration file"), "memory file not read: initial memory is not the configured one"),
]
STATUS_LINE = re.compile(r"Result:\s*(Secure|Insecure|Unknown)")


def run_verdict(returncode: int | None, output: str) -> tuple[str, str]:
    """(verdict, reason) for one Haunted run."""
    printed = STATUS_LINE.findall(output or "")
    name = EXIT.get(returncode) if returncode is not None else None
    if name is None:
        return "unrunnable", f"exit {returncode}: no Haunted verdict (crash, unsupported instruction or missing solver)"
    if not printed or printed[-1] != name:
        return "unrunnable", f"exit {returncode} ({name}) but printed status {printed[-1] if printed else 'none'}"
    if name == "Insecure":
        return "model_leak", "Insecure: speculative constant-time violation"
    if name == "Unknown":
        return "abstain", "Unknown: a limit was hit (depth, paths, solver, timeout, syscall)"
    for pat, why in SILENT_SKIP:
        if pat.search(output):
            return "abstain", "Secure but " + why
    return "safe", "Secure: exploration completed with every limit counter at zero"


def sample_verdict(spec: tuple[str, str], nospec: tuple[str, str]) -> tuple[str, str]:
    """Combine the speculation-on and speculation-off runs of one sample."""
    (sv, sr), (nv, nr) = spec, nospec
    if nv == "model_leak":
        return "broken", "Insecure with speculation off (sequential leak)"
    if sv == "model_leak":
        if nv == "safe":
            return "model_leak", "Insecure with speculation on, Secure with it off"
        return "abstain", f"Insecure with speculation on, but the speculation-off run is {nv} ({nr})"
    if sv == "safe":
        return "safe", sr
    return sv, sr
