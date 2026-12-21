#!/usr/bin/env python3
"""Choose the program to minimise per V1 violation group (prereg amendment 2026-12-20, item 1).

Population: the violation groups holding at least one program Revizor calls model leak at 10
replays (round 1 / V1 top-up). One program per group: the group's `original` if it is among the
leaking programs, otherwise the first leaking variant in name order (variants are named, not
numbered; name order is the fixed tie-break). The i5 paths (program, violation source dir with
reproduce.yaml and the recorded input_*.bin) come from the V1 top-up plans (~/rvzr_v1topup/{a,b}).
The pilot is a seeded random sample of 5 groups, drawn here before any run.

    python3 -m oracle.revizor.scripts.minimiser_population --plans plan_a.jsonl plan_b.jsonl \
        --out oracle/revizor/results/minimiser/population.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

PILOT_SEED = 20261221
PILOT_N = 5


def main(argv=None):
    from oracle.audit import run, sources as S
    ap = argparse.ArgumentParser()
    ap.add_argument("--plans", nargs="+", required=True, help="V1 top-up plan.jsonl files from the i5")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    pairs = S.load_pairs(run.PAIR_FILES)
    rev = S.revizor_topup(Path("oracle/revizor/results/v1_topup"), pairs,
                          Path.home() / "specexec-archive/audit25/input_class.json",
                          Path(".scratch/label-verification-replan/assets/25-unrunnable-labels.jsonl"))
    leaky = {}
    for k, v in rev.items():
        if v.verdict == "model_leak":
            g = v.meta["group"].split("_violation-", 1)[1]
            leaky.setdefault("violation-" + g, set()).add(v.meta["variant"])
    cells = {}
    for p in a.plans:
        for c in map(json.loads, open(p)):
            g = "violation-" + c["group"].split("_violation-", 1)[1]
            cells.setdefault((g, c["variant"]), c)
    rows = []
    for g in sorted(leaky):
        vs = leaky[g]
        v = "original" if "original" in vs else sorted(vs)[0]
        c = cells.get((g, v))
        if c is None:
            raise SystemExit(f"{g}/{v}: not in the top-up plans")
        rows.append({"group": g, "variant": v, "leaking_variants": sorted(vs), "asm": c["asm"],
                     "asm_sha256": c["asm_sha256"], "src_dir": c["src_dir"], "set": c["set"]})
    pilot = set(random.Random(PILOT_SEED).sample([r["group"] for r in rows], PILOT_N))
    for r in rows:
        r["pilot"] = r["group"] in pilot
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{len(rows)} groups; {sum(r['variant'] == 'original' for r in rows)} originals; "
          f"pilot: {sorted(pilot)}")


if __name__ == "__main__":
    main()
