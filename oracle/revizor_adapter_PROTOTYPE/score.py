"""PROTOTYPE, throwaway. Ticket: .scratch/revizor-harness-adapter/issues/06-adapter-prototype.md

Scores adapter.c output (one JSON line per run) with the rules fixed in tickets 03 and 05:
  - a plant is recovered when its predicted set is the strict top-scoring scorable set and has
    at least `floor` = max(4, rounds/100) hits (ties are not recovered);
  - leak (test 2) / broken (test 1) needs BOTH correct >= k*, the smallest k with
    Binomial(n, 1/S) tail < 1e-6, AND a real score that beats 99.9% of 1,000 shuffled-plant
    scorings (failing only the shuffle null = abstain);
  - pair scoring for every run if the boot's buddy hit rate is >= 25% (decided once per boot);
  - many short processes (owner, 2026-12-04, after diag_aslr): run.sh runs PROCS fresh processes per
    program, test and seed (tagged rep/proc/procs). Each process is scored at alpha/P and against
    1,000*P shuffles (pass = at most 1 in 1,000*P reaches the real score); the seed's verdict is
    leak/broken if ANY process passes, abstain_null if any fails only the null, else the negative.
    Untagged runs are their own group of 1 (the old rule).

    python3 score.py out/<stamp>/adapter.jsonl
"""
from __future__ import annotations

import json
import math
import random
import sys
from collections import defaultdict

ALPHA = 1e-6
NULL_N = 1000


def tail(n: int, k: int, p: float) -> float:
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def k_star(n: int, S: int, alpha: float = ALPHA) -> int | None:
    for k in range(n + 1):
        if tail(n, k, 1 / S) < alpha:
            return k
    return None


def recovered(hits: list[int], units: list[int], target: int, floor: int) -> bool:
    best = max(hits[u] for u in units)
    tops = [u for u in units if hits[u] == best]
    return len(tops) == 1 and tops[0] == target and best >= floor


def score_run(r: dict, pair: bool, rng: random.Random, P: int = 1) -> dict:
    out = {"program": r["program"], "test": r["test"], "seed": r["seed"], "seconds": r["seconds"],
           "rep": r.get("rep"), "proc": r.get("proc"), "scoring": "pair" if pair else "set"}
    if not r["calib_ok"]:
        return {**out, "verdict": "abstain_no_timing_gap"}
    if r["ssbd"] != "prctl_disable":
        return {**out, "verdict": "abstain_ssbd_failed"}
    bad = {s for s in range(64) if r["excluded_static"][s] or r["hot"][s]}
    if pair:
        units = [p for p in range(32) if 2 * p not in bad and 2 * p + 1 not in bad]
        key, tgt = "pair_hits", lambda pl: pl["set"] // 2
    else:
        units = [s for s in range(64) if s not in bad]
        key, tgt = "set_hits", lambda pl: pl["set"]
    plants = [pl for pl in r["plants"] if tgt(pl) in units]
    n, S = len(plants), len(units)
    if n == 0 or S < 2:
        return {**out, "verdict": "not_wrappable_no_scorable_sets", "S": S}
    targets = [tgt(pl) for pl in plants]
    real = sum(recovered(pl[key], units, t, r["floor"]) for pl, t in zip(plants, targets))
    ks = k_star(n, S, ALPHA / P)
    thr_ok = ks is not None and real >= ks
    null_n, null_ge, null_max = 0, None, None
    if thr_ok:  # the shuffle null only matters once the threshold is met
        null_n = NULL_N * P
        null = []
        for _ in range(null_n):
            sh = targets[:]
            rng.shuffle(sh)
            null.append(sum(recovered(pl[key], units, t, r["floor"]) for pl, t in zip(plants, sh)))
        null_ge, null_max = sum(x >= real for x in null), max(null)
    null_ok = thr_ok and null_ge <= 1
    pos, neg = ("leak", "no_recovery") if r["test"] == 2 else ("broken", "not_broken")
    verdict = pos if null_ok else ("abstain_null" if thr_ok else neg)
    calib = r["calib_set_hits"]
    hottest = sorted(range(64), key=lambda s: -calib[s])[:3]
    return {**out, "verdict": verdict, "correct": real, "n": n, "S": S, "k_star": ks,
            "null_n": null_n, "null_ge": null_ge, "null_max": null_max,
            "base_set": r["base_set"], "calib_hottest": [(s, calib[s]) for s in hottest],
            "hot_sets": [s for s in range(64) if r["hot"][s]]}


def group_verdict(test: int, verdicts: list[str]) -> str:
    pos, neg = ("leak", "no_recovery") if test == 2 else ("broken", "not_broken")
    if pos in verdicts:
        return pos
    if "abstain_null" in verdicts:
        return "abstain_null"
    if neg in verdicts:
        return neg
    return sorted(set(verdicts))[0]  # every process failed for the same harness reason


def main():
    runs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    rates = [r["buddy_hits"] / r["rounds"] for r in runs if r["calib_ok"]]
    ctl = [r["buddy_control_hits"] / r["rounds"] for r in runs if r["calib_ok"]]
    buddy = sum(rates) / len(rates) if rates else 0.0
    pair = buddy >= 0.25
    print(f"buddy-line hit rate (mean over {len(rates)} runs): {buddy:.3f}  non-buddy control: "
          f"{(sum(ctl) / len(ctl) if ctl else 0):.3f}  -> {'PAIR' if pair else 'SET'} scoring for every run")
    rng = random.Random(20261202)
    groups = defaultdict(list)
    for i, r in enumerate(runs):
        groups[(r["program"], r["test"], r.get("rep", f"run{i}"))].append(r)
    scored, seeds = [], []
    for (prog, test, rep), rs in groups.items():
        P = rs[0].get("procs", 1)
        ss = [score_run(r, pair, rng, P) for r in rs]
        scored += ss
        v = [x["verdict"] for x in ss]
        g = group_verdict(test, v)
        corr = sorted((x.get("correct", -1) for x in ss), reverse=True)
        ks = next((x["k_star"] for x in ss if x.get("k_star") is not None), None)
        seeds.append({"program": prog, "test": test, "rep": rep, "procs": len(rs), "verdict": g,
                      "k_star": ks, "correct_per_proc": corr,
                      "counts": {x: v.count(x) for x in sorted(set(v))}})
        print(f"{prog:<10} t{test} rep={rep!s:<4} P={len(rs):<3} k*={ks!s:<3} {g:<16} "
              f"counts={seeds[-1]['counts']}  correct(desc)={corr[:8]}")
    agg = defaultdict(list)
    for g in seeds:
        agg[(g["program"], g["test"])].append(g["verdict"])
    print("\nper program/test over seeds (each seed = any of its processes):")
    for (p, t), v in sorted(agg.items()):
        print(f"  {p:<12} test {t}: " + ", ".join(f"{x} x{v.count(x)}" for x in sorted(set(v))))
    json.dump({"buddy_rate": buddy, "pair_scoring": pair, "seeds": seeds, "runs": scored},
              open(sys.argv[1].replace(".jsonl", "_scored.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
