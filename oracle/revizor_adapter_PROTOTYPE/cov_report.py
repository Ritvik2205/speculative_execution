"""PROTOTYPE, throwaway. Ticket: .scratch/revizor-harness-adapter/issues/07-coverage-sample.md

Per-group and per-class coverage table from one cov_run.sh output dir:
  lift verdict (wrappable / not_wrappable_no_speculative_secret / not_wrappable_no_observable_transmit),
  then per variant and test: seeds positive (any-process rule, score.py) and the per-process
  positive fraction (firing is intermittent, ticket 06).
No pass/fail cut is invented here: "recovered" is reported both as all 5 seeds and as any seed.

    python3 cov_report.py out/cov_<stamp>
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

d = Path(sys.argv[1])
lifts = {}
for f in sorted(d.glob("*.lift.json")):
    s = json.loads(f.read_text())
    s = s[0] if isinstance(s, list) else s
    lifts[(s["class"], s["group"])] = s
sc = json.load(open(d / "adapter_scored.json")) if (d / "adapter_scored.json").exists() else {"seeds": [], "runs": []}

seeds = defaultdict(list)          # (tag, variant, test) -> seed verdicts
procs = defaultdict(lambda: [0, 0])  # (tag, variant, test) -> [positive processes, all]
for g in sc["seeds"]:
    tag, v = g["program"].split("/")
    seeds[(tag, v, g["test"])].append(g["verdict"])
for r in sc["runs"]:
    tag, v = r["program"].split("/")
    k = (tag, v, r["test"])
    procs[k][1] += 1
    procs[k][0] += r["verdict"] in ("leak", "broken")

POS = {2: "leak", 1: "broken"}


def cell(tag, v, t):
    vs = seeds.get((tag, v, t))
    if not vs:
        return "—", 0, 0
    p, n = procs[(tag, v, t)]
    pos = vs.count(POS[t])
    other = {x for x in vs if x not in (POS[t], "no_recovery", "not_broken")}
    return f"{pos}/{len(vs)} ({p}/{n} proc){' ' + ','.join(sorted(other)) if other else ''}", pos, len(vs)


per_cls = defaultdict(lambda: defaultdict(int))
print(f"{'class':<11} {'group':<24} {'lift':<38} {'orig t2':<20} {'orig t1':<20} {'fence t2':<20} {'fence t1':<20} reach")
for (cls, g), s in sorted(lifts.items()):
    tag = f"{cls}_{g}"
    c = per_cls[cls]
    c["groups"] += 1
    verdict = s["verdict"]
    c[verdict] += 1
    reach = s.get("variants", {}).get("original", {}).get("plantable_sets", "")
    cells = [cell(tag, v, t) for v, t in (("original", 2), ("original", 1), ("fence_all", 2), ("fence_all", 1))]
    if verdict == "wrappable" and cells[0][2]:
        c["ran"] += 1
        c["orig_t2_all_seeds"] += cells[0][1] == cells[0][2]
        c["orig_t2_any_seed"] += cells[0][1] > 0
        c["orig_t1_broken_seeds"] += cells[1][1]
        c["fence_t2_leak_seeds"] += cells[2][1]
        c["fence_t1_broken_seeds"] += cells[3][1]
        c["fence_groups_with_any_leak"] += cells[2][1] > 0
    print(f"{cls:<11} {g:<24} {verdict:<38} " + " ".join(f"{x[0]:<20}" for x in cells) + f" {reach}")

print("\nper class:")
for cls, c in sorted(per_cls.items()):
    w = c["wrappable"]
    print(f"  {cls}: groups {c['groups']}, wrappable {w}/{c['groups']}, "
          f"no_speculative_secret {c['not_wrappable_no_speculative_secret']}, "
          f"no_observable_transmit {c['not_wrappable_no_observable_transmit']}; run {c['ran']}")
    if c["ran"]:
        print(f"    original t2 leak on all seeds: {c['orig_t2_all_seeds']}/{c['ran']}, on any seed: {c['orig_t2_any_seed']}/{c['ran']}")
        print(f"    fence_all t2 leak seeds: {c['fence_t2_leak_seeds']} (groups {c['fence_groups_with_any_leak']}/{c['ran']}); "
              f"test 1 broken seeds: original {c['orig_t1_broken_seeds']}, fence_all {c['fence_t1_broken_seeds']}")
