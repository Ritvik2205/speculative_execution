"""PROTOTYPE, throwaway. Ticket: .scratch/revizor-harness-adapter/issues/06-adapter-prototype.md

Scores adapter.c output (one JSON line per run) with the rules fixed in tickets 03 and 05:
  - a plant is recovered when its predicted set is the strict top-scoring scorable set and has
    at least `floor` = max(4, rounds/100) hits (ties are not recovered);
  - leak (test 2) / broken (test 1) needs BOTH correct >= k*, the smallest k with
    Binomial(n, 1/S) tail < 1e-6, AND a real score that beats 99.9% of 1,000 shuffled-plant
    scorings (failing only the shuffle null = abstain);
  - pair scoring for every run if the boot's buddy hit rate is >= 25% (decided once per boot).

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


def k_star(n: int, S: int) -> int | None:
    for k in range(n + 1):
        if tail(n, k, 1 / S) < ALPHA:
            return k
    return None


def recovered(hits: list[int], units: list[int], target: int, floor: int) -> bool:
    best = max(hits[u] for u in units)
    tops = [u for u in units if hits[u] == best]
    return len(tops) == 1 and tops[0] == target and best >= floor


def score_run(r: dict, pair: bool, rng: random.Random) -> dict:
    out = {"program": r["program"], "test": r["test"], "seed": r["seed"], "seconds": r["seconds"],
           "scoring": "pair" if pair else "set"}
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
    null = []
    for _ in range(NULL_N):
        sh = targets[:]
        rng.shuffle(sh)
        null.append(sum(recovered(pl[key], units, t, r["floor"]) for pl, t in zip(plants, sh)))
    beats = sum(x < real for x in null)
    ks = k_star(n, S)
    thr_ok = ks is not None and real >= ks
    null_ok = beats >= 0.999 * NULL_N
    pos, neg = ("leak", "no_recovery") if r["test"] == 2 else ("broken", "not_broken")
    verdict = pos if thr_ok and null_ok else ("abstain_null" if thr_ok else neg)
    calib = r["calib_set_hits"]
    hottest = sorted(range(64), key=lambda s: -calib[s])[:3]
    return {**out, "verdict": verdict, "correct": real, "n": n, "S": S, "k_star": ks,
            "null_beaten": beats, "null_max": max(null),
            "base_set": r["base_set"], "calib_hottest": [(s, calib[s]) for s in hottest],
            "hot_sets": [s for s in range(64) if r["hot"][s]]}


def main():
    runs = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
    rates = [r["buddy_hits"] / r["rounds"] for r in runs if r["calib_ok"]]
    ctl = [r["buddy_control_hits"] / r["rounds"] for r in runs if r["calib_ok"]]
    buddy = sum(rates) / len(rates) if rates else 0.0
    pair = buddy >= 0.25
    print(f"buddy-line hit rate (mean over {len(rates)} runs): {buddy:.3f}  non-buddy control: "
          f"{(sum(ctl) / len(ctl) if ctl else 0):.3f}  -> {'PAIR' if pair else 'SET'} scoring for every run")
    rng = random.Random(20261202)
    scored = [score_run(r, pair, rng) for r in runs]
    for s in scored:
        extra = (f"{s['correct']}/{s['n']} k*={s['k_star']} S={s['S']} null_beaten={s['null_beaten']} "
                 f"null_max={s['null_max']} base_set={s['base_set']} calib_top={s['calib_hottest']} "
                 f"hot={s['hot_sets']}") if "correct" in s else ""
        print(f"{s['program']:<12} t{s['test']} seed={s['seed']:<20} {s['verdict']:<16} {s['seconds']:7.1f}s  {extra}")
    agg = defaultdict(list)
    for s in scored:
        agg[(s["program"], s["test"])].append(s["verdict"])
    print("\nper program/test over seeds:")
    for (p, t), v in sorted(agg.items()):
        print(f"  {p:<12} test {t}: " + ", ".join(f"{x} x{v.count(x)}" for x in sorted(set(v))))
    json.dump({"buddy_rate": buddy, "pair_scoring": pair, "runs": scored},
              open(sys.argv[1].replace(".jsonl", "_scored.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
