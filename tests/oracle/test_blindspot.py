"""Outcome scoring of the blind-spot matrix (no verifier runs)."""
from oracle.blindspot.build_matrix import outcome


def test_outcomes():
    assert outcome("leak", "leak") == "hit"
    assert outcome("leak", "model_leak") == "hit"
    assert outcome("leak", "safe") == "miss"
    assert outcome("safe", "leak") == "false_alarm"
    assert outcome("safe", "abstain") == "abstain"
    assert outcome("leak", "flaky") == "abstain"
    assert outcome("broken", "safe") == "miss"
    assert outcome("broken", "broken") == "hit"
    assert outcome(None, "leak") == "no_expected"
    assert outcome("undetermined", "safe") == "no_expected"
    assert outcome("unrunnable", "unrunnable") == "hit"
    assert outcome("leak", "out_of_model") == "out_of_model"
    assert outcome("leak", "circular") == "circular"


def test_broken_check_outcomes():
    assert outcome("broken", "broken", broken_check=True) == "hit"
    assert outcome("leak", "not_broken", broken_check=True) == "hit"
    assert outcome("safe", "broken", broken_check=True) == "false_alarm"
    assert outcome("broken", "not_broken", broken_check=True) == "miss"
    assert outcome("leak", "unrunnable", broken_check=True) == "abstain"
