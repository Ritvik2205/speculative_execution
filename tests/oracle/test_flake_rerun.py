"""Flake re-run: sampling, verdict rule and report on synthetic data."""
import json
import os
import random
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "oracle", "revizor", "scripts"))
import flake_rerun as fr  # noqa: E402


def test_prior_outcome_and_verdict():
    assert fr.prior_outcome([]) == "not_run"
    assert fr.prior_outcome(["violation"] * 3) == "vulnerable"
    assert fr.prior_outcome(["none"] * 3) == "mitigated"
    assert fr.prior_outcome(["violation", "none", "violation"]) == "split"
    assert fr.prior_outcome(["violation", "violation"]) == "split"  # fewer than 3 runs is not a label
    assert fr.prior_outcome(["violation", "error", "none"]) == "error"
    assert fr.verdict(["violation"] * 10) == "vulnerable"
    assert fr.verdict(["none"] * 10) == "mitigated"
    assert fr.verdict(["none"] * 9 + ["violation"]) == "flaky"
    assert fr.verdict(["none"] * 9 + ["error"]) == "error"


def test_spread_pick_covers_every_variant_before_repeating():
    pool = [{"set": "s", "variant": v, "i": i} for v in "abcd" for i in range(10)]
    got = fr.spread_pick(pool, 4, random.Random(0))
    assert sorted(c["variant"] for c in got) == list("abcd")
    assert len(fr.spread_pick(pool, 100, random.Random(0))) == 40


def test_parse_stats():
    s = fr.parse_stats("Inputs per test case: 200.0\nViolations: 1\n  Total Cls: 100.0\n  Effective Cls: 98.0\nDuration: 103.2\n")
    assert s["violations"] == 1 and s["effective_cls"] == 98.0 and s["duration"] == 103.2 and not s["smt_warning"]


def test_report_counts_flaky_cells(tmp_path, capsys):
    plan = [{"cell": 0, "cls": "SPECTRE_V1", "variant": "tail", "prior": "vulnerable"},
            {"cell": 1, "cls": "SPECTRE_V1", "variant": "twin", "prior": "mitigated"},
            {"cell": 2, "cls": "SPECTRE_V1", "variant": "original", "prior": "vulnerable"}]  # incomplete
    (tmp_path / "plan.jsonl").write_text("".join(json.dumps(c) + "\n" for c in plan))
    rows = [{"arm": "smt_on", "cell": 0, "rep": r, "outcome": "none" if r == 7 else "violation"} for r in range(10)]
    rows += [{"arm": "smt_on", "cell": 1, "rep": r, "outcome": "none"} for r in range(10)]
    rows += [{"arm": "smt_on", "cell": 2, "rep": r, "outcome": "violation"} for r in range(4)]
    (tmp_path / "runs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))

    class A:
        root = str(tmp_path)
    assert fr.cmd_report(A) == 0
    out = capsys.readouterr().out
    assert "2 cells with all 10 repetitions (1 incomplete, left out)" in out
    assert "| SPECTRE_V1 | vulnerable | 1 | 0/1" in out and "| SPECTRE_V1 | mitigated | 1 | 1/1" in out
    assert "k=7: 0, k=8: 1" in out
