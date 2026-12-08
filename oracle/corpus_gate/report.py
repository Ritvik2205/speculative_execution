"""Summarise the corpus label gate: per class, how many rows each verifier can
judge, what it says, and how that compares with the benign baseline judged in
the same run.

    python3 -m oracle.corpus_gate.report      # writes results/summary.md
"""
from __future__ import annotations

import collections
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "oracle" / "corpus_gate" / "results"
VERDICTS = ("leak", "safe", "abstain", "unrunnable")
SPEC = ("spectector_upstream", "spectector_combined_v2", "spectector_combined_v4")


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def main():
    rows = {r["key"]: r for r in map(json.loads, open(RES / "rows.jsonl"))}
    ver = collections.defaultdict(dict)
    for v in map(json.loads, open(RES / "verdicts.jsonl")):
        ver[v["key"]][v["verifier"]] = v
    by_cls = collections.defaultdict(list)
    for k, r in rows.items():
        by_cls[r["label"]].append(k)
    out = ["# Corpus label gate: summary", "",
           f"{len(rows)} unique rows (v54_train, v54_test, v55_train, corpus-derived pairs rows, "
           f"x86 benign baseline). Harness, Revizor and the emulator's broken check: unrunnable on "
           f"every row (a window is not a program).", "",
           "## Who can judge which rows", "",
           "| label | rows | x86 | translate without loss |", "|---|---|---|---|"]
    for c in sorted(by_cls):
        ks = by_cls[c]
        x86 = [k for k in ks if rows[k]["arch"] == "x86_64"]
        ok = [k for k in x86 if rows[k]["translation"]["status"] == "lossless_parsed"]
        out.append(f"| {c} | {len(ks)} | {len(x86)} | {len(ok)} |")
    for s in SPEC:
        out += ["", f"## {s} (rows that translate without loss)", "",
                "| label | n | leak | safe | abstain | unrunnable | leak rate (95% CI) |",
                "|---|---|---|---|---|---|---|"]
        for c in sorted(by_cls):
            ks = [k for k in by_cls[c] if rows[k]["translation"].get("status") == "lossless_parsed"]
            if not ks:
                continue
            cnt = collections.Counter(ver[k][s]["verdict"] for k in ks if s in ver[k])
            adj = cnt["leak"] + cnt["safe"]
            lo, hi = wilson(cnt["leak"], adj)
            rate = f"{cnt['leak']}/{adj} ({lo:.2f}-{hi:.2f})" if adj else "-"
            out.append(f"| {c} | {len(ks)} | " + " | ".join(str(cnt[v]) for v in VERDICTS) + f" | {rate} |")
        reasons = collections.Counter()
        for k, vv in ver.items():
            if s in vv and vv[s]["verdict"] == "abstain" and rows[k]["translation"].get("status") == "lossless_parsed":
                for r in vv[s]["reasons"]:
                    reasons[re.sub(r"\d+", "N", re.sub(r"\[.*\]|'[^']*'", "X", r))] += 1
        if reasons:
            out += ["", "Abstain reasons: " + "; ".join(f"{r} ({n})" for r, n in reasons.most_common(8))]
    text = "\n".join(out) + "\n"
    (RES / "summary.md").write_text(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
