#!/usr/bin/env python3
"""Score a func-edits run (prereg amendment 2026-12-23, third, items 4 and 9 to 11).

A family counts if the gate passed, its parent leaked again and its twin was not recovered. Inside it:
recovered with mistraining only = leak; an early fence or correct mask not recovered = safe; any other
variant not recovered = no_leak_seen, which is not a safe label.

    python3 -m oracle.harness.func.score_edits <results dir with jobs.json + runs.jsonl>
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

from oracle.harness.func.stage_edits import EARLY, LEAK, PAIRS, SAFE
from oracle.harness.pointer import report as R
from oracle.harness.pointer.score_counterfactual import load_gate

EARLY_PAIRS = [(a, b) for a in EARLY for b in ("fence_pre", "fence_mid", "twin")]
FENCE = [(a, b) for a in ("fence_post", "fence_else") for b in ("fence_pre", "fence_mid", "twin")]
MASK = [(a, "mask_ok") for a in ("mask_wide", "mask_reg")]


def score(jobs, runs, V) -> dict:
    tv = R.score(jobs, runs, V)
    pos, gate = load_gate(jobs, tv, V)
    crashed = {r["id"] for r in runs if r.get("crashed")}
    F: dict = collections.defaultdict(dict)
    J: dict = {}
    for j in jobs:
        if j["role"] is None:
            v = R.sample(tv.get(j["id"], {}), "programs", pos, False, V)[0]
            if j["id"] in crashed:
                v = "crash"
            elif v == "abstain" and tv.get(j["id"], {}).get("programs", {}).get(2) == "no_recovery":
                v = "safe"                          # nothing recovered with mistraining
            F[j["function_id"]][j["variant"]] = v
            J.setdefault(j["function_id"], j)
    fam, off = [], []
    for i, v in F.items():
        j = J[i]
        meta = {k: j[k] for k in ("distinct", "package", "opt", "calls")}
        why = "gate failed" if not (pos and gate) else ""
        if "body" in v:
            why = why or (f"parent is {v['body']}" if v["body"] != "leak" else f"twin is {v['twin']}" if v["twin"] != "safe" else "")
            lab = {} if why else {k: ("no_leak_seen" if v[k] == "safe" and k in LEAK + EARLY else v[k]) for k in v if k in SAFE + LEAK + EARLY}
            side = {**lab, "twin": "" if why else v["twin"]}
            good = [[a, b] for a, b in FENCE + MASK + EARLY_PAIRS if side.get(a) == "leak" and side.get(b) == "safe"]
            fam.append({"function": i, **meta, "counts": not why, "why_not": why, "verdicts": {k: v[k] for k in v if not k.startswith("off")},
                        "labels": lab, "contrasts": good,
                        "against_prediction": [k for k, x in lab.items() if x != ("safe" if k in SAFE else "leak")]})
        for k in v:
            if k.endswith("_body") and k.startswith("off"):
                b, t = v[k], v[k[:-4] + "twin"]
                res = "gate_failed" if not (pos and gate) else b if b == "crash" or t == "crash" else \
                    ("leak" if t == "safe" else f"leak_but_twin_{t}") if b == "leak" else "no_leak_seen" if b == "safe" else b
                off.append({"function": i, **meta, "offset": int(k[3:-5]), "result": res,
                            "moved_version_leaked": None if "body" not in v else not why})
    return {"posctl_load": pos, "gate_load": gate, "families": fam, "offsets": off,
            "controls": {j["id"]: R.sample(tv.get(j["id"], {}), "controls", pos, False, V)[0] for j in jobs if j["role"] is not None}}


def table(res: dict) -> str:
    fam, L = [f for f in res["families"] if f["counts"]], []
    L.append(f"load positive control: {res['posctl_load']}; load gate with func_v1 controls: {res['gate_load']}")
    again = {f["distinct"]: f["counts"] for f in res["families"]}
    zero = collections.defaultdict(list)
    for o in res["offsets"]:
        if o["offset"] == 0:
            zero[o["distinct"]].append(o["result"])
    n = sum("leak" in v and again.get(d, False) for d, v in zero.items())
    L += ["", f"Part A: {n} of {len(zero)} functions leak at offset 0 (criterion of 12 met without a move if at least 3: "
          f"{'yes' if n >= 3 else 'no'}; predicted 2 to 5)", "", "| function | offset 0, all programs | leaks at offsets (sweep program) | other results |", "|---|---|---|---|"]
    par = {f["function"] for f in res["families"]}
    for d, v in sorted(zero.items()):
        sw = sorted((o["offset"], o["result"]) for o in res["offsets"] if o["distinct"] == d and o["function"] in par)
        L.append(f"| {d}{'' if again.get(d) else ' (not counted)'} | {dict(collections.Counter(v))} | {[k for k, r in sw if r == 'leak']} | "
                 f"{dict(collections.Counter(r for _, r in sw if r != 'leak'))} |")
    kinds = lambda f, group: any([a, b] in f["contrasts"] for a, b in group)
    fe, ma = [f for f in fam if kinds(f, FENCE)], [f for f in fam if kinds(f, MASK)]
    ok = len(fe) >= 12 and len({f["package"] for f in fe}) >= 4 and len(ma) >= 10
    L += ["", f"Part B: {len(fam)} of {len(res['families'])} families count; fence contrast verified in {len(fe)} from "
          f"{len({f['package'] for f in fe})} packages; mask contrast in {len(ma)} "
          f"(works if at least 12 from 4, and 10: {'met' if ok else 'NOT met'})", "", "| variant | predicted | verdicts |", "|---|---|---|"]
    for k in SAFE + LEAK:
        L.append(f"| {k} | {'safe' if k in SAFE else 'leak'} | {dict(collections.Counter(f['labels'][k] for f in fam if k in f['labels']))} |")
    for f in res["families"]:
        if not f["counts"]:
            L.append(f"\nnot counted: {f['function']}: {f['why_not']}")
        elif f["against_prediction"]:
            L.append(f"\nagainst prediction: {f['function']}: {', '.join(k + ' = ' + f['labels'][k] for k in f['against_prediction'])}")
    return "\n".join(L)


def table_early(res: dict, first: dict | None = None) -> str:
    """Amendment 2026-12-23 (fourth), items 7 to 9. first: the third amendment's result, for repeatability."""
    fam = [f for f in res["families"] if f["counts"]]
    has = lambda f, group: any([a, b] in f["contrasts"] for a, b in group)
    ea, both = [f for f in fam if has(f, EARLY_PAIRS)], [f for f in fam if has(f, EARLY_PAIRS) and has(f, FENCE)]
    ok = len(both) >= 12 and len({f["package"] for f in both}) >= 4
    L = [f"load positive control: {res['posctl_load']}; load gate with func_v1 controls: {res['gate_load']}", "",
         f"Part C: {len(fam)} of {len(res['families'])} families count; early contrast in {len(ea)}, early and late in {len(both)} "
         f"from {len({f['package'] for f in both})} packages (works if at least 12 from 4: {'met' if ok else 'NOT met'})", "",
         "| variant | predicted | verdicts |", "|---|---|---|"]
    for k in ("fence_pre", "fence_mid", "fence_post", "fence_else", *EARLY, *PAIRS):
        L.append(f"| {k} | {'safe' if k in SAFE else 'leak'} | {dict(collections.Counter(f['labels'][k] for f in fam if k in f['labels']))} |")
    for f in res["families"]:
        if not f["counts"]:
            L.append(f"\nnot counted: {f['function']}: {f['why_not']}")
        elif f["against_prediction"]:
            L.append(f"\nagainst prediction: {f['function']}: {', '.join(k + ' = ' + f['labels'][k] for k in f['against_prediction'])}")
    if first:
        old = {f["function"]: f["verdicts"] for f in first["families"]}
        two = [(f["function"], k, old[f["function"]][k], v) for f in res["families"] for k, v in f["verdicts"].items() if k in old.get(f["function"], {})]
        L += ["", f"Same verdict as in the third amendment's run: {sum(a == b for *_, a, b in two)} of {len(two)}"]
        L += [f"- {i} {k}: {a} then {b}" for i, k, a, b in two if a != b]
    return "\n".join(L)


def main(argv=None):
    d = Path((argv or sys.argv[1:])[0])
    jobs = json.loads((d / "jobs.json").read_text())["jobs"]
    res = score(jobs, [json.loads(l) for l in open(d / "runs.jsonl") if l.strip()], R.harness_verdicts())
    (d / "edits.json").write_text(json.dumps(res, indent=1))
    if any(j.get("part") == "C" for j in jobs):
        print(table_early(res, json.loads((Path(__file__).parent / "results/func_edits_v1/edits.json").read_text())))
    else:
        print(table(res))


if __name__ == "__main__":
    main()
