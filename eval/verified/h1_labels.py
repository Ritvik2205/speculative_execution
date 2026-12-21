#!/usr/bin/env python3
"""Tier-H1 verified labels from existing Revizor replays (prereg amendment 2026-12-21, item 4).

Sources (10 replays per program on the violation's recorded inputs, i5-8300H):
  - V1 top-up (round 1, 2026-12-08): oracle/revizor/results/v1_topup via oracle.audit.sources;
  - class top-up (2026-12-20): ~/specexec-archive/i5/rvzr_classtopup/s (3 recorded + 7 new runs).
Rules:
  - leak: violation in 10 of 10 replays;
  - safe: 0 of 10, no errors, AND a fenced variant of a verified leak in the same violation group
    (more lfence lines than the group's least-fenced leaking program). A plain 0/10 says nothing
    about inputs Revizor did not try, so unpaired safes are reported but not labelled;
  - anything else (flaky, errors, unrunnable) gets no label.
Program text is read from the local i5 archive and checked against the recorded sha256.

    python3 -m eval.verified.h1_labels --v1-plans plan_a.jsonl plan_b.jsonl --out eval/verified/h1
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

ARCH = Path.home() / "specexec-archive/i5"
I5_HOME = "/home/ritvik/"
MECH = {"SPECTRE_V1": "PHT", "L1TF": "L1TF", "MDS": "stale-data assist forwarding",
        "SPECTRE_V4": "store bypass (Revizor V4 config; mechanism unconfirmed)"}


def local(path: str) -> Path:
    return ARCH / path.replace(I5_HOME, "")


def n_fences(text: str) -> int:
    return sum(l.strip().lower() == "lfence" for l in text.splitlines())


def v1_cells(plans):
    from oracle.audit import run, sources as S
    pairs = S.load_pairs(run.PAIR_FILES)
    rev = S.revizor_topup(Path("oracle/revizor/results/v1_topup"), pairs,
                          Path.home() / "specexec-archive/audit25/input_class.json",
                          Path(".scratch/label-verification-replan/assets/25-unrunnable-labels.jsonl"))
    plan = {}
    for p in plans:
        for c in map(json.loads, open(p)):
            plan[(c["group"], c["variant"])] = c
    seen = {}
    for v in rev.values():
        key = (v.meta["group"], v.meta["variant"])
        if key in seen:
            continue
        c = plan[key]
        runs = v.meta["prior_runs"] + v.meta["new_runs"]
        seen[key] = {"source": "v1_topup", "cls": "SPECTRE_V1", "group": key[0], "variant": key[1],
                     "asm": c["asm"], "asm_sha256": c["asm_sha256"], "runs": runs,
                     "revizor_verdict": v.verdict}
    return list(seen.values())


def classtopup_cells():
    R = ARCH / "rvzr_classtopup/s"
    plan = {c["cell"]: c for c in map(json.loads, open(R / "plan.jsonl"))}
    runs = collections.defaultdict(list)
    for r in map(json.loads, open(R / "runs.jsonl")):
        runs[r["cell"]].append(r["outcome"])
    return [{"source": "classtopup", "cls": c["cls"], "group": c["group"], "variant": c["variant"],
             "asm": c["asm"], "asm_sha256": c["asm_sha256"], "runs": c["prior_runs"] + runs[cell]}
            for cell, c in plan.items()]


def verdict(runs):
    if len(runs) < 10 or any(r not in ("violation", "none") for r in runs):
        return "no_label"
    v = runs.count("violation")
    return "leak" if v == len(runs) else "safe0" if v == 0 else "flaky"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1-plans", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    cells = v1_cells(a.v1_plans) + classtopup_cells()
    bad_hash = 0
    for c in cells:
        p = local(c["asm"])
        text = p.read_text() if p.exists() else None
        if text is None or hashlib.sha256(text.encode()).hexdigest() != c["asm_sha256"]:
            c["text"], c["v"] = None, "no_label"
            bad_hash += 1
            continue
        c["text"], c["v"] = text, verdict(c["runs"])
    by_group = collections.defaultdict(list)
    for c in cells:
        by_group[(c["cls"], c["group"])].append(c)
    labels, stats = [], collections.Counter()
    for (cls, g), cs in by_group.items():
        leaks = [c for c in cs if c["v"] == "leak"]
        floor = min((n_fences(c["text"]) for c in leaks), default=None)
        for c in cs:
            if c["v"] == "leak":
                lab = "leak"
            elif c["v"] == "safe0" and floor is not None and n_fences(c["text"]) > floor:
                lab = "safe"
            else:
                stats[(cls, "unlabelled:" + ("unpaired_safe0" if c["v"] == "safe0" else c["v"]))] += 1
                continue
            stats[(cls, lab)] += 1
            labels.append({"id": f"{c['source']}/{g}/{c['variant']}", "cls": cls, "mechanism": MECH[cls],
                           "label": lab, "tier": "H1", "verifier": "revizor-replay-10",
                           "group": g, "variant": c["variant"], "source": c["source"],
                           "asm_sha256": c["asm_sha256"], "replays": len(c["runs"]),
                           "violations": c["runs"].count("violation"), "text": c["text"]})
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "h1_labels.jsonl").write_text("".join(json.dumps(r) + "\n" for r in labels))
    groups_with_pair = collections.Counter()
    for (cls, g), cs in by_group.items():
        ls = {r["label"] for r in labels if r["group"] == g and r["cls"] == cls}
        if ls == {"leak", "safe"}:
            groups_with_pair[cls] += 1
    lines = ["# Tier-H1 verified labels from Revizor replays", "",
             "Prereg amendment 2026-12-21, item 4. Built by `eval/verified/h1_labels.py`. "
             f"Programs whose archived text did not match the recorded sha256: {bad_hash} (no label).", "",
             "| class (mechanism) | leak | safe (fenced variant) | groups with both | unlabelled |",
             "|---|---|---|---|---|"]
    for cls in MECH:
        un = {k[1].split(":", 1)[1]: v for k, v in stats.items() if k[0] == cls and k[1].startswith("unl")}
        lines.append(f"| {cls} ({MECH[cls]}) | {stats[(cls, 'leak')]} | {stats[(cls, 'safe')]} | "
                     f"{groups_with_pair[cls]} | {dict(un)} |")
    (out / "H1_LABELS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
