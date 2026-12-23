#!/usr/bin/env python3
"""Score a func_v1 run (prereg amendment 2026-12-23, second, items 6 to 9).

leak          planted value recovered with mistraining, not without; twin not recovered; gate passed
no_leak_seen  not recovered: NOT a safe label
A verified safe is only the twin of a function that leaked on the same boot.

    python3 -m oracle.harness.func.score_func <results dir with jobs.json + runs.jsonl>
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from oracle.harness.pointer import report as R
from oracle.harness.pointer.score_counterfactual import load_gate


def score(jobs, runs, V) -> dict:
    tv = R.score(jobs, runs, V)
    pos, gate = load_gate(jobs, tv, V)
    fs = collections.defaultdict(dict)
    for j in jobs:
        if j["role"] is None:
            fs[j["function_id"]][j["variant"]] = (R.sample(tv.get(j["id"], {}), "programs", pos, False, V)[0], j)
    crashed = {r["id"] for r in runs if r.get("crashed")}
    out = []
    for i, v in fs.items():
        (b, j), (t, jt) = v["body"], v["twin"]
        t2 = tv.get(j["id"], {}).get("programs", {}).get(2)
        if not (pos and gate):
            res = "gate_failed"
        elif j["id"] in crashed or jt["id"] in crashed:
            res = "crash"
        elif b == "leak":
            res = "leak" if t == "safe" else f"leak_but_twin_{t}"
        elif b == "safe" or t2 == "no_recovery":
            res = "no_leak_seen"
        else:
            res = str(b)
        out.append({"function": i, "result": res, "body": b, "twin": t,
                    **{k: j[k] for k in ("distinct", "package", "opt", "bound_from", "x_in", "use", "window_insns",
                                         "shared_line", "moved", "calls", "aliases")}})
    return {"posctl_load": pos, "gate_load": gate, "functions": out,
            "controls": {j["id"]: R.sample(tv.get(j["id"], {}), "controls", pos, False, V)[0]
                         for j in jobs if j["role"] is not None}}


def table(res: dict) -> str:
    fs = res["functions"]
    leak = [f for f in fs if f["result"] == "leak"]
    d, pk = {f["distinct"] for f in leak}, {f["package"] for f in leak}
    L = [f"load positive control: {res['posctl_load']}; load gate with func_v1 controls: {res['gate_load']}",
         f"leaks with a clean twin: {len(leak)} programs, {len(d)} distinct functions, {len(pk)} packages "
         f"(works if at least 12 and 4: {'met' if len(d) >= 12 and len(pk) >= 4 else 'NOT met'})", "",
         "| bound | X in | shared line | result | programs | distinct |", "|---|---|---|---|---|---|"]
    g = collections.defaultdict(list)
    for f in fs:
        g[f["bound_from"], f["x_in"], f["shared_line"], f["result"]].append(f["distinct"])
    L += [f"| {b} | {x} | {'yes' if s else 'no'} | {r} | {len(v)} | {len(set(v))} |" for (b, x, s, r), v in sorted(g.items())]
    for name, sel, rule in (("memory bound", lambda f: f["bound_from"] == "memory", "predicted at least 60% leak"),
                            ("constant bound, X an argument", lambda f: f["bound_from"] == "constant" and f["x_in"] == "arg",
                             "predicted at most 20% leak")):
        a = {f["distinct"] for f in fs if sel(f)}
        L.append(f"\n{name}: {len({f['distinct'] for f in leak if sel(f)})} of {len(a)} distinct functions leak ({rule})")
    return "\n".join(L)


def main(argv=None):
    d = Path((argv or sys.argv[1:])[0])
    jobs = json.loads((d / "jobs.json").read_text())["jobs"]
    runs = [json.loads(l) for l in open(d / "runs.jsonl") if l.strip()]
    res = score(jobs, runs, R.harness_verdicts())
    (d / "functions.json").write_text(json.dumps(res, indent=1))
    print(table(res))


if __name__ == "__main__":
    main()
