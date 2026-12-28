#!/usr/bin/env python3
"""Score a func-cuts run (prereg 2026-12-28, second, item 2).

A family counts if the gate passed, its parent leaked again on this boot and its twin was not recovered. Inside it:
`rewire_off` recovered with mistraining only = leak, else no label; a cut not recovered = safe, but only if the
family also counts; a cut that is recovered = leak, against the prediction.

    python3 -m oracle.harness.func.score_cuts <results dir with jobs.json + runs.jsonl>      # writes cuts.json
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from oracle.harness.func.stage_cuts import CUTS, KEEPS
from oracle.harness.pointer import report as R
from oracle.harness.pointer.score_counterfactual import load_gate


def label(kind: str, verdict: str) -> str:
    """The label of one variant in a family that counts."""
    return "no_leak_seen" if verdict == "safe" and kind in KEEPS else verdict


def why_not(v: dict, gate: bool) -> str:
    if not gate:
        return "gate failed"
    if v.get("body") != "leak":
        return f"parent is {v.get('body')}"
    return "" if v.get("twin") == "safe" else f"twin is {v.get('twin')}"


def score(jobs, runs, V) -> dict:
    tv = R.score(jobs, runs, V)
    pos, gate = load_gate(jobs, tv, V)
    crashed = {r["id"] for r in runs if r.get("crashed")}
    fam, first = collections.defaultdict(dict), {}
    for j in jobs:
        if j["role"] is not None:
            continue
        v = R.sample(tv.get(j["id"], {}), "programs", pos, False, V)[0]
        if j["id"] in crashed:
            v = "crash"
        elif v == "abstain" and tv.get(j["id"], {}).get("programs", {}).get(2) == "no_recovery":
            v = "safe"                                  # nothing recovered with mistraining
        fam[j["function_id"]][j["variant"]] = v
        first.setdefault(j["function_id"], j)
    out = []
    for i, v in fam.items():
        why = why_not(v, bool(pos and gate))
        lab = {} if why else {k: label(k, v[k]) for k in (*CUTS, *KEEPS) if k in v}
        out.append({"function": i, **{k: first[i][k] for k in ("distinct", "package", "opt", "calls")}, "counts": not why,
                    "why_not": why, "verdicts": v, "labels": lab,
                    "against_prediction": [k for k, x in lab.items() if x != ("safe" if k in CUTS else "leak")]})
    return {"posctl_load": pos, "gate_load": gate, "families": out}


def main(argv=None):
    d = Path((argv or sys.argv[1:])[0])
    jobs = json.loads((d / "jobs.json").read_text())["jobs"]
    res = score(jobs, [json.loads(l) for l in open(d / "runs.jsonl") if l.strip()], R.harness_verdicts())
    (d / "cuts.json").write_text(json.dumps(res, indent=1))
    ok = [f for f in res["families"] if f["counts"]]
    print(f"positive control {res['posctl_load']}, gate {res['gate_load']}; {len(ok)} of {len(res['families'])} families count, "
          f"{len({f['distinct'] for f in ok})} functions")
    for k in (*CUTS, *KEEPS):
        print(f"  {k}: {dict(collections.Counter(f['labels'][k] for f in ok if k in f['labels']))}")
    for f in res["families"]:
        if f["why_not"] or f["against_prediction"]:
            print("  ", f["function"], f["why_not"] or {k: f["labels"][k] for k in f["against_prediction"]})


if __name__ == "__main__":
    main()
