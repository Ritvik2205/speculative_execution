"""The pre-registered agreement rules (docs/prereg/2026-11-30-agreement-rules.md)."""
from oracle.audit.rules import (B_ABSTAIN, B_BROKEN, B_DISAGREE, B_FLAKY, B_LEAK, B_MODEL_LEAK,
                                B_NO_VERIFIER, B_SAFE, B_SINGLE, B_UNRUNNABLE, any_model_leak,
                                control_outcome, hardware_decides, leak_hw_safe_symbolic, majority,
                                pair, primary, rejection, unanimous)


def P(**v):
    return primary(v, "PHT")


def test_step_order_broken_beats_everything():
    assert P(broken_check="broken", harness="leak", revizor="model_leak").bucket == B_BROKEN
    assert P(harness="broken", revizor="model_leak").bucket == B_BROKEN


def test_flaky_beats_tiers():
    assert P(harness="leak", revizor="flaky").bucket == B_FLAKY


def test_tier_a_harness_leak_alone_and_logs_blind_spot():
    o = P(harness="leak", spectector="safe", revizor="abstain")
    assert o.bucket == B_LEAK and o.label == "leak" and o.flags == ["blind_spot:spectector"]


def test_tier_b_needs_two_independent_and_no_safe():
    assert P(spectector="model_leak", revizor="model_leak").bucket == B_MODEL_LEAK
    assert P(spectector="model_leak", revizor="model_leak", harness="safe").bucket == B_DISAGREE


def test_spectector_variants_are_one_voter():
    # Combined does not vote on PHT, and even if both ran they are one code base.
    v = {"spectector": "model_leak", "spectector_combined": "model_leak"}
    assert primary(v, "PHT").bucket == B_SINGLE
    assert primary({"spectector_combined": "model_leak", "revizor": "model_leak"},
                   "branch_target_injection").bucket == B_MODEL_LEAK


def test_verified_safe_and_single_platform_flag():
    o = P(revizor="safe", harness="safe")
    assert o.bucket == B_SAFE and "single_platform" in o.flags
    assert "single_platform" not in P(revizor="safe", spectector="safe").flags


def test_single_verifier_tier_c():
    assert P(revizor="model_leak", spectector="abstain").bucket == B_SINGLE
    assert P(revizor="safe").label == "safe"


def test_abstain_unrunnable_no_verifier():
    assert P(spectector="abstain", revizor="unrunnable").bucket == B_ABSTAIN
    assert P(spectector="unrunnable", revizor="unrunnable").bucket == B_UNRUNNABLE
    assert primary({"revizor": "model_leak"}, "BHI").bucket == B_NO_VERIFIER


def test_non_voters_are_ignored():
    # Spectector is not a round 1 voter on L1TF.
    assert primary({"revizor": "model_leak", "spectector": "safe"}, "L1TF").bucket == B_SINGLE


def test_pair_rule_no_partial_credit():
    assert pair(P(spectector="model_leak", revizor="model_leak"), P(revizor="safe", spectector="safe")) == "verified_pair"
    assert pair(P(spectector="model_leak", revizor="model_leak"), P(revizor="safe")) == "not_verified"


def test_comparison_rules():
    v = {"harness": "abstain", "spectector": "safe", "revizor": "model_leak"}
    assert unanimous(v, "PHT") is None
    assert hardware_decides(v, "PHT") == "leak"
    assert leak_hw_safe_symbolic(v, "PHT") is None
    assert majority(v, "PHT") == "undefined"          # two voters voted
    assert any_model_leak(v, "PHT") == "leak"
    v3 = {"harness": "leak", "spectector": "safe", "revizor": "model_leak"}
    assert majority(v3, "PHT") == "leak"
    assert unanimous({"harness": "safe", "spectector": "safe", "revizor": "safe"}, "PHT") == "safe"


def test_controls_missed_vs_uncovered():
    assert control_outcome("positive", P(revizor="model_leak")) == "uncovered"
    assert control_outcome("positive", P(revizor="safe", spectector="safe")) == "missed"
    assert control_outcome("positive", P(revizor="model_leak", spectector="safe")) == "missed"
    assert control_outcome("negative", P(harness="leak")) == "false_leak"


def test_rejection_judged_on_pht_others_demote():
    ok = P(harness="leak")
    rows = [("PHT", "positive", ok)] * 40 + [("PHT", "negative", P(revizor="safe", spectector="safe"))]
    assert not rejection(rows, 0.5)["rejected"]
    miss = P(revizor="safe", spectector="safe")
    r = rejection(rows + [("PHT", "positive", miss)] * 3, 0.5)
    assert r["rejected"] and "missed" in r["reasons"][0]
    r = rejection(rows + [("L1TF", "positive", primary({"revizor": "safe"}, "L1TF"))], 0.5)
    assert not r["rejected"] and r["demoted_classes"] == []      # tier C single safe = uncovered
    r = rejection(rows, 0.05)
    assert r["rejected"] and "verified set" in r["reasons"][0]
