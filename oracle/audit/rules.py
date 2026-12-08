"""The pre-registered agreement rules, as pure functions.

Source of truth: docs/prereg/2026-11-30-agreement-rules.md, with its dated
amendments in section 8. This module implements:

  * the primary rule (section 2), with round 1 voters per class (amendment
    2026-12-08, fourth) and N = 10 for flaky (amendment 2026-12-08, third);
  * the pair rule (section 2, "Pairs");
  * the five comparison rules (section 4);
  * the control rejection test (section 5, amended 2026-12-08, second).

Verdicts are the seven of GLOSSARY.md: leak, model_leak, safe, abstain,
unrunnable, broken, flaky. Turning a tool's raw output into one of them happens
before this module (oracle/audit/sources.py); nothing here reads tool output.
"""
from __future__ import annotations

from dataclasses import dataclass, field

LEAK, MODEL_LEAK, SAFE = "leak", "model_leak", "safe"
ABSTAIN, UNRUNNABLE, BROKEN, FLAKY = "abstain", "unrunnable", "broken", "flaky"
VERDICTS = (LEAK, MODEL_LEAK, SAFE, ABSTAIN, UNRUNNABLE, BROKEN, FLAKY)
LEAKY = (LEAK, MODEL_LEAK)
VOTED = (LEAK, MODEL_LEAK, SAFE)

# Buckets (section 6).
B_BROKEN, B_FLAKY = "broken", "flaky"
B_LEAK, B_MODEL_LEAK, B_SAFE = "verified_leak", "verified_model_leak", "verified_safe"
B_SINGLE, B_DISAGREE = "single_verifier", "disagreement"
B_UNRUNNABLE, B_ABSTAIN, B_NO_VERIFIER = "unrunnable", "all_abstain", "no_verifier"
VERIFIED = (B_LEAK, B_MODEL_LEAK, B_SAFE)
BUCKETS = (B_LEAK, B_MODEL_LEAK, B_SAFE, B_SINGLE, B_DISAGREE, B_FLAKY, B_BROKEN,
           B_UNRUNNABLE, B_ABSTAIN, B_NO_VERIFIER)

# Round 1 voters per mechanism class (amendment 2026-12-08, fourth).
ROUND1_VOTERS = {
    "PHT": ("harness", "spectector", "revizor"),
    "store_bypass": ("harness",),
    "branch_target_injection": ("revizor", "spectector_combined"),
    "return_misprediction": ("revizor", "spectector_combined"),
    "L1TF": ("revizor",),
    "stale_data_assist_forwarding": ("revizor",),
    "unknown_mechanism": ("revizor",),
}
NO_VERIFIER_CLASSES = ("RETBLEED", "BHI", "INCEPTION")
# Verifiers that share a code base count as one (blind-spot matrix: upstream and
# Combined share their errors). Revizor and the harness are independent (section 2).
INDEPENDENCE_GROUP = {"spectector": "spectector", "spectector_combined": "spectector",
                      "revizor": "revizor", "harness": "harness"}
HARDWARE = ("revizor", "harness")
SYMBOLIC = ("spectector", "spectector_combined")
# Not a voter: the speculation-off run (step 1 only).
BROKEN_CHECK = "broken_check"


@dataclass
class Outcome:
    bucket: str
    label: str | None = None            # "leak" | "safe" | None
    flags: list[str] = field(default_factory=list)
    voters: dict[str, str] = field(default_factory=dict)


def _groups(votes: dict[str, str]) -> dict[str, str]:
    """Collapse voters of one code base into one vote. A group's vote is a
    leak or safe only if its members do not contradict each other."""
    by: dict[str, set] = {}
    for v, d in votes.items():
        by.setdefault(INDEPENDENCE_GROUP.get(v, v), set()).add(d)
    out = {}
    for g, ds in by.items():
        leaky, safe = ds & set(LEAKY), SAFE in ds
        if leaky and safe:
            out[g] = "contradiction"
        elif leaky:
            out[g] = LEAK if LEAK in leaky else MODEL_LEAK
        elif safe:
            out[g] = SAFE
        elif FLAKY in ds:
            out[g] = FLAKY
        elif ABSTAIN in ds:
            out[g] = ABSTAIN
        else:
            out[g] = UNRUNNABLE
    return out


def primary(verdicts: dict[str, str], mechanism: str) -> Outcome:
    """Section 2, steps 1-7, in order. `verdicts` maps verifier -> verdict and
    may include the broken check and verifiers that do not vote on this class
    (they are ignored)."""
    if mechanism in NO_VERIFIER_CLASSES:
        return Outcome(B_NO_VERIFIER)
    voters = ROUND1_VOTERS.get(mechanism)
    if voters is None:
        raise ValueError(f"unknown mechanism class {mechanism!r}")
    votes = {v: verdicts[v] for v in voters if v in verdicts}
    o = Outcome(B_ABSTAIN, voters=votes)
    # 1. Broken: the speculation-off run leaks (the broken check, or the harness's test 1).
    if verdicts.get(BROKEN_CHECK) == BROKEN or BROKEN in votes.values():
        o.bucket = B_BROKEN
        return o
    # 2. Flaky: any voting verifier.
    if FLAKY in votes.values():
        o.bucket = B_FLAKY
        return o
    # 3. Tier A: the harness returns leak, alone enough.
    if votes.get("harness") == LEAK:
        o.bucket, o.label = B_LEAK, LEAK
        others = [v for v, d in votes.items() if v != "harness" and d == SAFE]
        if others:
            o.flags.append("blind_spot:" + ",".join(sorted(others)))
        return o
    g = _groups(votes)
    leaky = [k for k, d in g.items() if d in LEAKY]
    safe = [k for k, d in g.items() if d == SAFE]
    if "contradiction" in g.values() or (leaky and safe):
        o.bucket = B_DISAGREE                                   # 7
        return o
    if len(leaky) >= 2:
        o.bucket, o.label = B_MODEL_LEAK, LEAK                  # 4
    elif len(safe) >= 2:
        o.bucket, o.label = B_SAFE, SAFE                        # 5
    elif len(leaky) + len(safe) == 1:
        o.bucket, o.label = B_SINGLE, (LEAK if leaky else SAFE)  # 6
    elif votes and all(d == UNRUNNABLE for d in votes.values()):
        o.bucket = B_UNRUNNABLE
    else:
        o.bucket = B_ABSTAIN
    if o.bucket in (B_MODEL_LEAK, B_SAFE) and set(leaky or safe) <= set(HARDWARE):
        o.flags.append("single_platform")
    return o


def pair(leak_side: Outcome, safe_side: Outcome) -> str:
    """Section 2, Pairs: no partial credit."""
    if leak_side.bucket in (B_LEAK, B_MODEL_LEAK) and safe_side.bucket == B_SAFE:
        return "verified_pair"
    return "not_verified"


# --- comparison rules (section 4); none of them produces verified labels -----

def _voted(verdicts, mechanism):
    voters = ROUND1_VOTERS.get(mechanism, ())
    return {v: verdicts[v] for v in voters if verdicts.get(v) in VOTED}


def _label(ds):
    leaky, safe = any(d in LEAKY for d in ds), SAFE in ds
    return None if (leaky and safe) or not ds else (LEAK if leaky else SAFE)


def unanimous(verdicts, mechanism):
    voters = ROUND1_VOTERS.get(mechanism, ())
    ds = [verdicts.get(v) for v in voters]
    if not voters or any(d not in VOTED for d in ds):
        return None
    return _label(ds)


def hardware_decides(verdicts, mechanism):
    return _label([d for v, d in _voted(verdicts, mechanism).items() if v in HARDWARE])


def leak_hw_safe_symbolic(verdicts, mechanism):
    vv = _voted(verdicts, mechanism)
    hw_leak = any(vv.get(v) in LEAKY for v in HARDWARE)
    sym_safe = any(vv.get(v) == SAFE for v in SYMBOLIC)
    if hw_leak and sym_safe:
        return None
    return LEAK if hw_leak else SAFE if sym_safe else None


def majority(verdicts, mechanism):
    """Undefined with two voters (section 4): returns 'undefined'."""
    ds = [LEAK if d in LEAKY else SAFE for d in _voted(verdicts, mechanism).values()]
    if len(ds) == 2:
        return "undefined"
    n_leak = ds.count(LEAK)
    if not ds or n_leak * 2 == len(ds):
        return None
    return LEAK if n_leak * 2 > len(ds) else SAFE


def any_model_leak(verdicts, mechanism):
    ds = list(_voted(verdicts, mechanism).values())
    return LEAK if any(d in LEAKY for d in ds) else SAFE if ds else None


COMPARISON = {"unanimous": unanimous, "hardware_decides": hardware_decides,
              "leak_hw_safe_symbolic": leak_hw_safe_symbolic, "majority": majority,
              "any_model_leak": any_model_leak}


# --- controls (section 5, amendment 2026-12-08, second) ----------------------

def control_outcome(role: str, o: Outcome) -> str:
    """'missed' | 'uncovered' | 'ok' for a positive; 'false_leak' | 'ok' for a negative."""
    if role == "positive":
        if o.bucket in (B_LEAK, B_MODEL_LEAK):
            return "ok"
        if o.bucket in (B_SAFE, B_DISAGREE):
            return "missed"
        return "uncovered"
    if role == "negative":
        return "false_leak" if o.bucket in (B_LEAK, B_MODEL_LEAK) else "ok"
    raise ValueError(role)


def rejection(control_rows: list[tuple[str, str, Outcome]], verified_share_v1: float) -> dict:
    """control_rows: (mechanism, role, outcome). Rejection is judged on PHT;
    any miss or false leak in another class demotes that class."""
    res = {"rejected": False, "reasons": [], "demoted_classes": []}
    pht = [(r, control_outcome(r, o)) for m, r, o in control_rows if m == "PHT"]
    pos = [x for r, x in pht if r == "positive"]
    missed = pos.count("missed")
    if pos and missed / len(pos) > 0.05:
        res["rejected"] = True
        res["reasons"].append(f"PHT: {missed}/{len(pos)} positive controls missed (> 5%)")
    if any(x == "false_leak" for r, x in pht if r == "negative"):
        res["rejected"] = True
        res["reasons"].append("PHT: a negative control labelled leak")
    if verified_share_v1 < 0.10:
        res["rejected"] = True
        res["reasons"].append(f"verified set {verified_share_v1:.1%} of audited V1 samples (< 10%)")
    for m in sorted({m for m, _, _ in control_rows} - {"PHT"}):
        xs = [control_outcome(r, o) for mm, r, o in control_rows if mm == m]
        if "missed" in xs or "false_leak" in xs:
            res["demoted_classes"].append(m)
    return res
