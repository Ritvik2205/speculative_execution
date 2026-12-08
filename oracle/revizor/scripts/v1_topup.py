#!/usr/bin/env python3
"""v1_topup.py: bring the V1 hardware labels behind the audit pairs from 3 to 10 replays.

Ticket "Top up the V1 hardware labels to ten replays". Prereg amendment
2026-12-08 (third): a Revizor label votes only with 10 replays; its 3 recorded
label runs count toward the 10 when program, configuration, recorded inputs and
executor build match, so each program needs 7 more.

Population: every program on either side of a SPECTRE_V1 pair in
eval/pairs/data/pairs_hw.jsonl and eval/pairs/data/pool2/pairs_hw_pool2.jsonl,
matched to its archived label cell by (violation group, variant). Each program
is run once even when several pairs share it.

Two phases, run back to back in one launch:
  a  a pre-registered random sample of pairs, stratified by (pair file, kind),
     proportional with at least one pair per stratum (seed and size below);
  b  every remaining program.

  sample  (Mac)  write a/plan.jsonl, b/plan.jsonl, topup_meta.json
  report  (Mac)  per program: 3 recorded + 7 new outcomes -> 10-replay verdict;
                 per pair: both sides' verdicts

The run itself is `flake_rerun.py run --arms smt_on --max-reps 7` on each phase
root (the labels were all made with SMT on).
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flake_rerun as fr  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
PAIR_FILES = ["eval/pairs/data/pairs_hw.jsonl", "eval/pairs/data/pool2/pairs_hw_pool2.jsonl"]
SEED = 20261208
SAMPLE_PAIRS = 200
NEW_REPS = 7


def v1_pairs() -> list[dict]:
    out = []
    for f in PAIR_FILES:
        for line in open(ROOT / f):
            r = json.loads(line)
            if r["cls"] == "SPECTRE_V1":
                out.append({"file": Path(f).name, "pair_id": r["pair_id"], "kind": r["kind"],
                            "group": r["base"].split("::")[1],
                            "sides": dict(zip(("leak", "safe"), r["kind"].split("|")))})
    return out


def cell_index(archive: str) -> dict:
    """(violation group, variant) -> the label cell. Prefer a cell with 3 recorded runs."""
    idx = {}
    for c in fr.load_cells(archive):
        if c["cls"] != "SPECTRE_V1":
            continue
        key = (c["group"].split("_")[-1], c["variant"])
        old = idx.get(key)
        if old is not None and old["asm_sha256"] != c["asm_sha256"]:
            raise SystemExit(f"two different programs for {key}")
        if old is None or (len(c["prior_runs"]) >= 3 > len(old["prior_runs"])):
            idx[key] = c
    return idx


def stratified(pairs: list[dict], k: int, rng: random.Random) -> list[dict]:
    by = collections.defaultdict(list)
    for p in pairs:
        by[(p["file"], p["kind"])].append(p)
    keys = sorted(by)
    n = len(pairs)
    quota = {s: max(1, int(k * len(by[s]) / n)) for s in keys}
    rest = sorted(keys, key=lambda s: -(k * len(by[s]) / n - int(k * len(by[s]) / n)))
    i = 0
    while sum(quota.values()) < k and i < len(rest):
        if quota[rest[i]] < len(by[rest[i]]):
            quota[rest[i]] += 1
        i += 1
    out = []
    for s in keys:
        pool = sorted(by[s], key=lambda p: p["pair_id"])
        rng.shuffle(pool)
        out += pool[:quota[s]]
    return out


def cmd_sample(a) -> int:
    rng = random.Random(SEED)
    idx = cell_index(a.archive)
    pairs = v1_pairs()
    missing = [(p["pair_id"], v) for p in pairs for v in p["sides"].values() if (p["group"], v) not in idx]
    if missing:
        raise SystemExit(f"{len(missing)} pair sides have no archived cell, e.g. {missing[:3]}")
    chosen = stratified(pairs, SAMPLE_PAIRS, rng)
    chosen_ids = {p["pair_id"] for p in chosen}
    out = Path(a.out)
    phases = {"a": [], "b": []}
    seen = set()
    for phase, ps in (("a", chosen), ("b", [p for p in pairs if p["pair_id"] not in chosen_ids])):
        for p in ps:
            for v in p["sides"].values():
                c = idx[(p["group"], v)]
                if c["asm_sha256"] in seen:
                    continue
                seen.add(c["asm_sha256"])
                phases[phase].append({**c, "stratum": c["prior"], "arms": ["smt_on"]})
    for phase, cells in phases.items():
        d = out / phase
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "plan.jsonl", "w") as f:
            for i, c in enumerate(cells):
                f.write(json.dumps({**c, "cell": i}) + "\n")
    meta = {"seed": SEED, "sample_pairs": len(chosen), "population_pairs": len(pairs),
            "new_reps_per_program": NEW_REPS,
            "programs": {k: len(v) for k, v in phases.items()},
            "programs_with_3_recorded_runs": {k: sum(len(c["prior_runs"]) >= 3 for c in v)
                                              for k, v in phases.items()},
            "sample_by_stratum": dict(sorted(collections.Counter(
                f"{p['file']}:{p['kind']}" for p in chosen).items())),
            "sample_pair_ids": sorted(chosen_ids)}
    (out / "topup_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({k: v for k, v in meta.items() if k != "sample_pair_ids"}, indent=1))
    return 0


def cmd_controls(a) -> int:
    """Phase c: the V1 control programs (frozen registry, amendment 2026-12-08 second) that
    phases a and b do not replay, so each control has 10 replays for the rejection test."""
    idx = cell_index(a.archive)
    reg = json.load(open(Path(__file__).resolve().parents[3] / "oracle/controls/controls.json"))["controls"]
    planned = set()
    for phase in ("a", "b"):
        f = Path(a.out) / phase / "plan.jsonl"
        if f.exists():
            planned |= {json.loads(l)["asm_sha256"] for l in open(f)}
    cells = []
    for c in reg:
        m = re.match(r"^revizor/SPECTRE_V1/(violation-[\d-]+)/(\w+)$", c["id"])
        if not m:
            continue
        cell = idx.get((m.group(1), m.group(2)))
        if cell is None:
            raise SystemExit(f"control {c['id']} has no archived cell")
        if cell["asm_sha256"] in planned:
            continue
        planned.add(cell["asm_sha256"])
        cells.append({**cell, "stratum": cell["prior"], "arms": ["smt_on"], "control": c["id"], "role": c["role"]})
    d = Path(a.out) / "c"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "plan.jsonl", "w") as f:
        for i, c in enumerate(cells):
            f.write(json.dumps({**c, "cell": i}) + "\n")
    print(f"phase c: {len(cells)} control programs not in phases a/b -> {d / 'plan.jsonl'}")
    for c in cells:
        print(" ", c["control"], c["role"], c["prior_runs"])
    return 0


def ten_replay_verdict(prior: list[str], new: list[str]) -> str:
    """Prereg amendment 2026-12-08 (third): any split of 10 is flaky."""
    runs = prior[:3] + new
    if len(runs) < 10:
        return "incomplete"
    return fr.verdict(runs)


def cmd_report(a) -> int:
    out = Path(a.root)
    prog = {}
    for phase in ("a", "b", "c"):
        d = out / phase
        if not (d / "plan.jsonl").exists():
            continue
        plan = {c["cell"]: c for c in map(json.loads, open(d / "plan.jsonl"))}
        new = collections.defaultdict(list)
        if (d / "runs.jsonl").exists():
            for r in map(json.loads, open(d / "runs.jsonl")):
                new[r["cell"]].append(r["outcome"])
        for i, c in plan.items():
            prog[(c["group"].split("_")[-1], c["variant"])] = {
                "phase": phase, "prior": c["prior"], "verdict": ten_replay_verdict(c["prior_runs"], new[i])}
    lines = ["# V1 label top-up: 10-replay verdicts", ""]
    for phase in ("a", "b", "c"):
        ps = [p for p in prog.values() if p["phase"] == phase]
        if not ps:
            continue
        t = collections.Counter((p["prior"], p["verdict"]) for p in ps)
        lines += [f"## Phase {phase}: {len(ps)} programs", "", "| 3-run label | 10-replay verdict | programs |",
                  "|---|---|---|"] + [f"| {k[0]} | {k[1]} | {v} |" for k, v in sorted(t.items())] + [""]
    pc = collections.Counter()
    for p in v1_pairs():
        v = tuple(prog.get((p["group"], p["sides"][s]), {}).get("verdict", "missing") for s in ("leak", "safe"))
        pc[(prog.get((p["group"], p["sides"]["leak"]), {}).get("phase"), v)] += 1
    lines += ["## Pairs (leak side, safe side)", "", "| phase | leak side | safe side | pairs |", "|---|---|---|---|"]
    lines += [f"| {k[0]} | {k[1][0]} | {k[1][1]} | {v} |" for k, v in sorted(pc.items(), key=str)]
    text = "\n".join(lines) + "\n"
    (out / "report.md").write_text(text)
    print(text)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("controls")
    c.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    c.add_argument("--out", default="oracle/revizor/results/v1_topup")
    s = sub.add_parser("sample")
    s.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    s.add_argument("--out", required=True)
    r = sub.add_parser("report")
    r.add_argument("--root", required=True)
    a = ap.parse_args(argv)
    return {"sample": cmd_sample, "report": cmd_report, "controls": cmd_controls}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
