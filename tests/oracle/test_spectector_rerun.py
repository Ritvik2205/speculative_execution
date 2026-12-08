"""Pair-side Spectector verdicts for the injected pairs (label rule of eval/pairs/build.py)."""
from oracle.audit.spectector_rerun import side_verdict


def test_leak_side_needs_attacker_dependence():
    assert side_verdict("leak", "safe", "leak")[0] == "model_leak"
    assert side_verdict("leak", "leak", "leak")[0] == "abstain"       # leaks with no attacker
    assert side_verdict("leak", "abstain", "leak")[0] == "abstain"
    assert side_verdict("safe", None, "leak")[0] == "safe"


def test_safe_side_is_the_victim_verdict():
    assert side_verdict("safe", None, "safe")[0] == "safe"
    assert side_verdict("leak", None, "safe")[0] == "model_leak"
    assert side_verdict("abstain", None, "safe")[0] == "abstain"
    assert side_verdict(None, None, "safe")[0] == "unrunnable"
