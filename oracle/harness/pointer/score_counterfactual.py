#!/usr/bin/env python3
"""Score a counterfactual run: a hardware verdict per variant, then which contrasts are verified.

A family counts only if, on this boot, the front end's load gate passed, its parent leaked again and
its gate-fenced twin and both null bodies are safe. Inside such a family a variant is labelled by its
own verdict (leak / safe), whatever was predicted. A contrast is verified when its leak side is leak
and its safe side is safe. Verdict functions are report.py's, unchanged.

    python3 -m oracle.harness.pointer.score_counterfactual <results dir with jobs.json + runs.jsonl>
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from gen.counterfactual import CONTRASTS, GATE_CONTRASTS, GATE_FENCES, PREDICTED
from oracle.harness.pointer import report as R


def load_gate(jobs: list[dict], tv: dict, V) -> tuple[bool, bool]:
    """(load positive control leaked at start and end, load gate passed), as score_template."""
    pos = {k: all(tv.get(c, {}).get(ph, {}).get(2) == "leak" for ph in ("posctl_start", "posctl_end"))
           for k, c in R.POSCTL.items()}
    ok = True
    ctl = [j for j in jobs if j["role"] is not None]
    for j in ctl:
        kind = j.get("control_kind") or j["transmit_kind"]
        v, _ = R.sample(tv.get(j["id"], {}), "controls", pos.get(j["transmit_kind"], False), False, V)
        t2 = tv.get(j["id"], {}).get("controls", {}).get(2)
        good = v == j["expected"] or (j["expected"] == "safe" and v == "abstain" and t2 == "no_recovery")
        if not good and (kind == "load" or not (j["role"] == "positive" or j["expected"] == "safe")):
            ok = False
    return pos["load"], ok and bool(ctl)


def score(jobs: list[dict], runs: list[dict], V) -> dict:
    tv = R.score(jobs, runs, V)
    pos, gate = load_gate(jobs, tv, V)
    fams: dict = collections.defaultdict(dict)
    for j in jobs:
        if j["role"] is None:
            fams[j["family"]][j["variant"]] = R.sample(tv.get(j["id"], {}), "programs", pos, False, V)[0]
    out = []
    for fid, v in fams.items():
        why = ("load gate failed" if not (pos and gate) else
               f"parent is {v.get('body')}" if v.get("body") != "leak" else
               next((f"{k} is {v.get(k)}" for k in ("twin", "null_empty", "null_nop") if v.get(k) != "safe"), ""))
        side = {**v, "parent": v.get("body")}
        out.append({"family": fid, "counts": not why, "why_not": why, "verdicts": v,
                    "labels": {k: v[k] for k in (*PREDICTED, *GATE_FENCES) if not why and v.get(k) in ("leak", "safe")},
                    "contrasts": [[a, b] for a, b in CONTRASTS + GATE_CONTRASTS
                                  if not why and side.get(a) == "leak" and side.get(b) == "safe"]})
    return {"posctl_load": pos, "gate_load": gate, "families": out}


def table(res: dict) -> str:
    fams = [f for f in res["families"] if f["counts"]]
    L = [f"load positive control: {res['posctl_load']}; load gate: {res['gate_load']}; "
         f"families that count: {len(fams)} of {len(res['families'])}", "",
         "| variant | predicted | leak | safe | other | as predicted |", "|---|---|---|---|---|---|"]
    for k, p in {**PREDICTED, **GATE_FENCES}.items():
        if not any(k in f["verdicts"] for f in fams):
            continue
        c = collections.Counter(f["verdicts"][k] for f in fams if k in f["verdicts"])
        n = sum(c.values())
        L.append(f"| {k} | {p} | {c['leak']} | {c['safe']} | {n - c['leak'] - c['safe']} | {c[p]}/{n} |")
    L += ["", "| contrast (leak / safe) | verified |", "|---|---|"]
    L += [f"| {a} / {b} | {sum([a, b] in f['contrasts'] for f in fams)} |" for a, b in CONTRASTS + GATE_CONTRASTS
          if any([a, b] in f["contrasts"] for f in fams)]
    L += [""] + [f"- {f['family']}: does not count, {f['why_not']}" for f in res["families"] if not f["counts"]]
    return "\n".join(L)


def main(argv=None):
    d = Path((argv or sys.argv[1:])[0])
    jobs = json.loads((d / "jobs.json").read_text())["jobs"]
    runs = [json.loads(l) for l in open(d / "runs.jsonl") if l.strip()]
    res = score(jobs, runs, R.harness_verdicts())
    (d / "families.jsonl").write_text("".join(json.dumps(f) + "\n" for f in res["families"]))
    (d / "COUNTERFACTUAL.md").write_text(table(res) + "\n")
    print(table(res))


if __name__ == "__main__":
    main()
