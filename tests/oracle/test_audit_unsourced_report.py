"""Row-level join and primary rule for the unsourced-rows audit (synthetic verdicts only)."""
from oracle.audit.unsourced_report import build, row_verdicts, wilson


def row(**kw):
    r = {"key": "k", "label": "LEAK", "class": "SPECTRE_V1", "family": "fastspec", "program": "p.s",
         "program_on_disk": True, "window_in_program": True, "in_gadget_function": True,
         "round1_sample": None}
    r.update(kw)
    return r


def spec(verdict, versions=None, pid="fastspec/p.s", cls="SPECTRE_V1"):
    return {(pid, cls): {"program_id": pid, "class": cls, "verdict": verdict, "versions": versions}}


def test_single_spectector_model_leak_is_tier_c_and_holds():
    x = build([row()], spec("model_leak"), {}, {})[0]
    assert x["bucket"] == "single_verifier" and x["new"] == "leak" and x["holds"]


def test_spectector_safe_on_leak_row_does_not_hold():
    x = build([row()], spec("safe"), {}, {})[0]
    assert x["new"] == "safe" and not x["holds"]


def test_broken_program_is_excluded():
    b = {("fastspec/p.s", "SPECTRE_V1"): {"verdict": "broken"}}
    x = build([row()], spec("model_leak"), b, {})[0]
    assert x["bucket"] == "broken" and not x["holds"]


def test_flaky_spectector():
    assert build([row()], spec("flaky"), {}, {})[0]["bucket"] == "flaky"


def test_combined_votes_on_branch_target_injection():
    r = row(**{"class": "SPECTRE_V2", "family": "safeside"})
    v = row_verdicts(r, spec("abstain", "2", "safeside/p.s", "SPECTRE_V2"), {}, {})
    assert v == {"spectector_combined": "abstain"}
    assert build([r], spec("abstain", "2", "safeside/p.s", "SPECTRE_V2"), {}, {})[0]["bucket"] == "all_abstain"


def test_no_verifier_class():
    r = row(**{"class": "RETBLEED", "family": "c_vulns"})
    assert build([r], {}, {}, {})[0]["bucket"] == "no_verifier"


def test_no_program_row():
    r = row(family="phase7", program=None, program_on_disk=False)
    x = build([r], {}, {}, {})[0]
    assert x["bucket"] == "no_program" and x["family"] == "internal"


def test_round1_sample_takes_round1_verdicts():
    r = row(family="spectector-benchmarks", round1_sample="kocher/clang/01/any.o0")
    r1 = {"kocher/clang/01/any.o0": {"verdicts": {"spectector": "model_leak", "harness": "leak",
                                                   "broken_check": "safe"}}}
    x = build([r], {}, {}, r1)[0]
    assert x["bucket"] == "verified_leak" and x["holds"]


def test_benign_row_safe_holds():
    r = row(label="SAFE", **{"class": "SPECTRE_V1"})
    assert build([r], spec("safe"), {}, {})[0]["holds"]


def test_wilson():
    lo, hi = wilson(50, 100)
    assert 0.40 < lo < 0.41 and 0.59 < hi < 0.60
