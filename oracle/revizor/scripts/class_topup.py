#!/usr/bin/env python3
"""class_topup.py: bring a pre-registered sample of the non-PHT hardware labels to ten replays.

Ticket "Cross-tool agreement audit on the pairs" (non-PHT round 1). Prereg
amendment 2026-12-08 (third): a Revizor label votes only with 10 replays; its 3
recorded label runs count when program, configuration, recorded inputs and
executor match, so each program needs 7 more. Owner decision 2026-12-17 (prereg
amendment 2026-12-17, third): only a stratified sample of about 100 pairs per
class is topped up; every other non-PHT label stays uncovered in round 1.

Population: every L1TF, MDS and SPECTRE_V4 pair in eval/pairs/data/pairs_hw.jsonl
and eval/pairs/data/pool2/pairs_hw_pool2.jsonl, each side matched to its archived
label cell by (violation group, variant). A program is run once even when several
pairs share it. A program that already has 10 SMT-on replays in the Revizor flake
re-run (oracle/revizor/results/flake_rerun_261203/) is not run again; it is
recorded as covered_by_flake_rerun.

Two phases, run back to back in one launch:
  s  the sample: SAMPLE_PAIRS_PER_CLASS pairs per class, stratified by (pair
     file, kind), proportional with at least one pair per stratum (v1_topup's
     stratified()), one generator seeded with SEED, classes in CLASSES order;
  c  the non-V1 Revizor control programs of the frozen registry
     (oracle/controls/controls.json: revizor/{L1TF,MDS,SPECTRE_V4}/*, originals
     and fence_all) that phase s does not run and the flake re-run does not cover.

  sample  (Mac)  write s/plan.jsonl, c/plan.jsonl, src_dirs.txt, topup_meta.json
  report  (Mac)  per program: 10-replay verdict; per class; per sampled pair

The run itself is `flake_rerun.py run --arms smt_on --max-reps 7` on each phase
root (class_topup_launch.sh).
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
import v1_topup as v1  # noqa: E402  (stratified(): the V1 sample's draw, reused unchanged)

ROOT = Path(__file__).resolve().parents[3]
PAIR_FILES = v1.PAIR_FILES
CLASSES = ("L1TF", "MDS", "SPECTRE_V4")
SEED = 20261217
SAMPLE_PAIRS_PER_CLASS = 100
NEW_REPS = 7
SECONDS_PER_RUN = 95
FLAKE_ROOT = "oracle/revizor/results/flake_rerun_261203"
CONTROLS = "oracle/controls/controls.json"
CONTROL_RE = re.compile(r"^revizor/(L1TF|MDS|SPECTRE_V4)/(violation-[\d-]+)/(\w+)$")


def class_pairs(root: Path = ROOT, classes=CLASSES) -> list[dict]:
    out = []
    for f in PAIR_FILES:
        for line in open(root / f):
            r = json.loads(line)
            if r["cls"] in classes:
                out.append({"file": Path(f).name, "pair_id": r["pair_id"], "kind": r["kind"],
                            "cls": r["cls"], "group": r["base"].split("::")[1],
                            "sides": dict(zip(("leak", "safe"), r["kind"].split("|")))})
    return out


def cell_index(cells: list[dict], classes=CLASSES) -> dict:
    """(violation group, variant) -> the label cell, for the given classes. Prefer a cell with
    3 recorded runs. Two different programs under one key abort."""
    idx = {}
    for c in cells:
        if c["cls"] not in classes:
            continue
        key = (c["group"].split("_")[-1], c["variant"])
        old = idx.get(key)
        if old is not None and old["asm_sha256"] != c["asm_sha256"]:
            raise SystemExit(f"two different programs for {key}")
        if old is None or (len(c["prior_runs"]) >= 3 > len(old["prior_runs"])):
            idx[key] = c
    return idx


def flake_covered(flake_root: Path, reps: int = 10) -> dict:
    """asm_sha256 -> flake re-run cell, for cells with `reps` SMT-on replays."""
    if not (flake_root / "plan.jsonl").exists():
        return {}
    plan = {c["cell"]: c for c in map(json.loads, open(flake_root / "plan.jsonl"))}
    done = collections.defaultdict(set)
    if (flake_root / "runs.jsonl").exists():
        for r in map(json.loads, open(flake_root / "runs.jsonl")):
            if r["arm"] == "smt_on":
                done[r["cell"]].add(r["rep"])
    return {plan[c]["asm_sha256"]: plan[c] for c, rs in done.items() if len(rs) >= reps}


def archive_src(src_dir: str, archive: str) -> str | None:
    """The source directory's path relative to the archive root, or None. Label runs made under
    ~/speculative_execution/rvzr_runs on the i5 are archived under rvzr_runs/ (no prefix)."""
    rel = src_dir.replace(fr.I5_HOME + "/", "")
    for cand in (rel, re.sub(r"^speculative_execution/", "", rel)):
        p = Path(archive) / cand
        if (p / "reproduce.yaml").is_file() and any(p.glob("input_*.bin")):
            return cand
    return None


def draw(pairs: list[dict], idx: dict, covered: dict, registry: list[dict],
         seed: int = SEED, k: int = SAMPLE_PAIRS_PER_CLASS) -> tuple[dict, dict]:
    """Phases s and c plus the sample record. Pure: no file is read or written."""
    missing = [(p["pair_id"], v) for p in pairs for v in p["sides"].values() if (p["group"], v) not in idx]
    if missing:
        raise SystemExit(f"{len(missing)} pair sides have no archived cell, e.g. {missing[:3]}")
    rng = random.Random(seed)
    phases = {"s": [], "c": []}
    seen, per_class = set(), {}
    for cls in CLASSES:
        mine = [p for p in pairs if p["cls"] == cls]
        chosen = v1.stratified(mine, k, rng) if mine else []
        progs, cov, new = set(), set(), 0
        for p in chosen:
            for v in p["sides"].values():
                c = idx[(p["group"], v)]
                progs.add(c["asm_sha256"])
                if c["asm_sha256"] in covered:
                    cov.add(c["asm_sha256"])
                    continue
                if c["asm_sha256"] in seen:
                    continue
                seen.add(c["asm_sha256"])
                phases["s"].append({**c, "stratum": c["prior"], "arms": ["smt_on"], "sample_class": cls})
                new += 1
        both = sum(all(idx[(p["group"], v)]["asm_sha256"] in covered for v in p["sides"].values())
                   for p in chosen)
        per_class[cls] = {
            "population_pairs": len(mine),
            "population_programs": len({idx[(p["group"], v)]["asm_sha256"] for p in mine
                                        for v in p["sides"].values()}),
            "sample_pairs": len(chosen), "sample_programs": len(progs),
            "covered_by_flake_rerun": len(cov), "pairs_with_both_sides_covered_by_flake_rerun": both,
            "new_programs_phase_s": new,
            "sample_by_stratum": dict(sorted(collections.Counter(
                f"{p['file']}:{p['kind']}" for p in chosen).items())),
            "sample_pair_ids": sorted(p["pair_id"] for p in chosen)}
    ctrl_cov = []
    for c in registry:
        m = CONTROL_RE.match(c["id"])
        if not m:
            continue
        cell = idx.get((m.group(2), m.group(3)))
        if cell is None:
            raise SystemExit(f"control {c['id']} has no archived cell")
        if cell["asm_sha256"] in covered:
            ctrl_cov.append(c["id"])
            continue
        if cell["asm_sha256"] in seen:
            continue
        seen.add(cell["asm_sha256"])
        phases["c"].append({**cell, "stratum": cell["prior"], "arms": ["smt_on"], "sample_class": m.group(1),
                            "control": c["id"], "role": c["role"]})
    for ph in phases.values():
        for i, c in enumerate(ph):
            c["cell"] = i
    all_cells = phases["s"] + phases["c"]
    meta = {"seed": seed, "sample_pairs_per_class": k, "new_reps_per_program": NEW_REPS,
            "seconds_per_run_estimate": SECONDS_PER_RUN, "flake_rerun_root": FLAKE_ROOT,
            "per_class": per_class,
            "controls_covered_by_flake_rerun": sorted(ctrl_cov),
            "programs": {ph: len(v) for ph, v in phases.items()},
            "programs_with_3_recorded_runs": {ph: sum(len(c["prior_runs"]) >= 3 for c in v)
                                              for ph, v in phases.items()},
            "estimated_hours": {ph: round(len(v) * NEW_REPS * SECONDS_PER_RUN / 3600, 1)
                                for ph, v in phases.items()},
            "src_dirs": len({c["src_dir"] for c in all_cells}),
            "programs_src_in_archive_same_path": sum(c["src_in_archive"] for c in all_cells),
            "programs_src_in_archive_other_path": sum(not c["src_in_archive"] for c in all_cells)}
    return phases, meta


def cmd_sample(a) -> int:
    cells = fr.load_cells(a.archive)
    idx = cell_index(cells)
    covered = flake_covered(ROOT / FLAKE_ROOT)
    registry = json.load(open(ROOT / CONTROLS))["controls"]
    phases, meta = draw(class_pairs(), idx, covered, registry)
    out = Path(a.out)
    for ph, cs in phases.items():
        d = out / ph
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "plan.jsonl", "w") as f:
            for c in cs:
                f.write(json.dumps(c) + "\n")
    # source directories to stage on the i5: archive path <TAB> path under <phase root>/src/
    # (flake_rerun.resolve_src looks there first, then at the original i5 path)
    stage, lost = {}, []
    for c in (c for cs in phases.values() for c in cs):
        a_rel = archive_src(c["src_dir"], a.archive)
        if a_rel is None:
            lost.append(c["src_dir"])
        stage[c["src_dir"]] = (a_rel, c["src_dir"].replace(fr.I5_HOME + "/", ""))
    if lost:
        raise SystemExit(f"{len(set(lost))} source directories are not in the archive, e.g. {lost[:3]}")
    (out / "src_stage.tsv").write_text("".join(f"{x}\t{y}\n" for x, y in sorted(stage.values())))
    meta["src_dirs_to_stage"] = len(stage)
    meta["src_dirs_archived_under_other_path"] = sum(x != y for x, y in stage.values())
    (out / "topup_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps({k: ({c: {kk: vv for kk, vv in d.items() if kk != "sample_pair_ids"}
                           for c, d in v.items()} if k == "per_class" else v)
                      for k, v in meta.items()}, indent=1))
    return 0


# --------------------------------------------------------------------------- report
def cmd_report(a) -> int:
    out = Path(a.root)
    prog = {}       # (group suffix, variant) -> {phase, cls, prior, verdict}
    for ph in ("s", "c"):
        d = out / ph
        if not (d / "plan.jsonl").exists():
            continue
        plan = {c["cell"]: c for c in map(json.loads, open(d / "plan.jsonl"))}
        new = collections.defaultdict(list)
        if (d / "runs.jsonl").exists():
            for r in sorted(map(json.loads, open(d / "runs.jsonl")), key=lambda r: r["rep"]):
                if r["arm"] == "smt_on":
                    new[r["cell"]].append(r["outcome"])
        for i, c in plan.items():
            prog[(c["group"].split("_")[-1], c["variant"])] = {
                "phase": ph, "cls": c["cls"], "prior": c["prior"],
                "verdict": v1.ten_replay_verdict(c["prior_runs"], new[i])}
    fl = Path(a.flake_root)
    if (fl / "plan.jsonl").exists():
        plan = {c["cell"]: c for c in map(json.loads, open(fl / "plan.jsonl"))}
        runs = collections.defaultdict(list)
        for r in sorted(map(json.loads, open(fl / "runs.jsonl")), key=lambda r: r["rep"]):
            if r["arm"] == "smt_on":
                runs[r["cell"]].append(r["outcome"])
        for i, rs in runs.items():
            c = plan[i]
            if c["cls"] in CLASSES and len(rs) >= 10:
                prog.setdefault((c["group"].split("_")[-1], c["variant"]), {
                    "phase": "flake_rerun", "cls": c["cls"], "prior": c["prior"], "verdict": fr.verdict(rs[:10])})
    meta = json.load(open(out / "topup_meta.json"))
    lines = ["# Non-PHT label top-up: 10-replay verdicts", "",
             "Programs: phase s (the sample), phase c (controls), and the flake re-run's SMT-on cells "
             "(10 replays already).", ""]
    for cls in CLASSES:
        ps = [p for p in prog.values() if p["cls"] == cls]
        t = collections.Counter((p["phase"], p["prior"], p["verdict"]) for p in ps)
        lines += [f"## {cls}: {len(ps)} programs", "", "| source | 3-run label | 10-replay verdict | programs |",
                  "|---|---|---|---|"] + [f"| {k[0]} | {k[1]} | {k[2]} | {v} |" for k, v in sorted(t.items())] + [""]
    sample = {pid for d in meta["per_class"].values() for pid in d["sample_pair_ids"]}
    pc = collections.Counter()
    for p in class_pairs():
        v = tuple(prog.get((p["group"], p["sides"][s]), {}).get("verdict", "missing") for s in ("leak", "safe"))
        pc[(p["cls"], "sample" if p["pair_id"] in sample else "outside", v)] += 1
    lines += ["## Pairs (leak side, safe side)", "", "| class | sample | leak side | safe side | pairs |",
              "|---|---|---|---|---|"]
    lines += [f"| {k[0]} | {k[1]} | {k[2][0]} | {k[2][1]} | {v} |" for k, v in sorted(pc.items(), key=str)]
    text = "\n".join(lines) + "\n"
    (out / "report.md").write_text(text)
    print(text)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    s.add_argument("--out", default=str(ROOT / "oracle/revizor/results/class_topup"))
    r = sub.add_parser("report")
    r.add_argument("--root", default=str(ROOT / "oracle/revizor/results/class_topup"))
    r.add_argument("--flake-root", default=str(ROOT / FLAKE_ROOT))
    a = ap.parse_args(argv)
    return {"sample": cmd_sample, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
