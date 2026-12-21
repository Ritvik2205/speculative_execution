#!/usr/bin/env python3
"""Score a template run (stage_template.py stage) per body: template leak / body safe / abstain.

Template leak (prereg amendment 2026-12-20, second; tier A of 2026-12-21): body test 2 leak with test 1
not broken (harness contract_verdict = leak), fenced twin not a leak, both null-body controls not a leak,
and the gate for the body's transmit kind passed. Verdict functions are report.py's (unchanged); the
stale pointer-lift flag lift_broken is ignored, as stage_template.py now stages it off.

    python3 -m oracle.harness.pointer.score_template <results dir with jobs.json + runs.jsonl>
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from oracle.harness.pointer import report as R


def main(argv=None):
    d = Path((argv or sys.argv[1:])[0])
    V = R.harness_verdicts()
    jobs = json.loads((d / "jobs.json").read_text())["jobs"]
    runs = [json.loads(l) for l in open(d / "runs.jsonl") if l.strip()]
    tv = R.score(jobs, runs, V)
    posctl = {k: all(tv.get(c, {}).get(ph, {}).get(2) == "leak" for ph in ("posctl_start", "posctl_end"))
              for k, c in R.POSCTL.items()}
    gate = {"load": True, "store": True}
    for j in jobs:
        if j["role"] is None:
            continue
        kind = j.get("control_kind") or j["transmit_kind"]
        v, _ = R.sample(tv.get(j["id"], {}), "controls", posctl.get(j["transmit_kind"], False), False, V)
        t = tv.get(j["id"], {}).get("controls", {})
        ok = (v == j["expected"]) or (j["expected"] == "safe" and v == "abstain" and t.get(2) == "no_recovery")
        if not ok:
            for k in ([kind] if j["role"] == "positive" or j["expected"] == "safe" else ["load", "store"]):
                gate[k] = False
    bodies = collections.defaultdict(dict)
    for j in jobs:
        if j["role"] is not None:
            continue
        bid, var = j["id"].split("/")[1], j["variant"]
        v, why = R.sample(tv.get(j["id"], {}), "programs", posctl[j["transmit_kind"]], False, V)
        t = tv.get(j["id"], {}).get("programs", {})
        crashed = sum(1 for r in runs if r["id"] == j["id"] and r.get("crashed"))
        bodies[bid][var] = {"v": v, "t2": t.get(2), "t1": t.get(1), "crashed": crashed, "job": j}
    out, tally = [], collections.Counter()
    for bid, vs in bodies.items():
        b = vs["body"]
        kind = b["job"]["transmit_kind"]
        controls_clean = all(vs[x]["v"] != "leak" for x in ("twin", "null_empty", "null_nop") if x in vs)
        if b["v"] == "leak" and controls_clean and gate[kind]:
            res = "template_leak"
        elif b["v"] == "leak" and controls_clean:
            res = f"leak_but_{kind}_gate_failed"
        elif b["v"] == "leak":
            res = "leak_but_control_leaks"
        elif b["crashed"]:
            res = "abstain_crash"
        elif b["v"] == "safe" or b["t2"] == "no_recovery":
            res = "body_safe"
        else:
            res = "abstain_" + str(b["v"])
        tally[(b["job"].get("source_cond") or bid.rsplit("_", 1)[0], kind, res)] += 1
        out.append({"body": bid, "result": res, "transmit_kind": kind, "K": b["job"]["K"],
                    "mode": b["job"]["mode"], **{f"{x}_v": vs[x]["v"] for x in vs},
                    "body_t2": b["t2"], "body_t1": b["t1"], "body_crashed": b["crashed"]})
    (d / "bodies.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
    L = [f"posctl: {posctl}  gate: {gate}", "", "| source | transmit | result | bodies |", "|---|---|---|---|"]
    L += [f"| {s} | {k} | {r} | {n} |" for (s, k, r), n in sorted(tally.items())]
    print("\n".join(L))
    return out


if __name__ == "__main__":
    main()
