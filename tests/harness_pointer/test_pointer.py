import json
from pathlib import Path

import pytest

from oracle.harness.pointer import lift, report

CTL = Path("oracle/harness/pointer/controls")


@pytest.mark.parametrize("name,status,kind,broken", [
    ("pos_load_chase", "wrappable", "load", False),
    ("pos_store_chase", "wrappable", "store", False),
    ("pos_load_byte8", "wrappable", "load", False),
    ("neg_no_deref", "abstain", None, None),
    ("broken_arch_read", "wrappable", "load", True),
])
def test_lift_controls(name, status, kind, broken):
    r = lift.lift_text((CTL / f"{name}.s").read_text())
    assert r["status"] == status
    if status == "wrappable":
        assert r["transmit_kind"] == kind and r["lift_broken"] == broken
        lines = [a["line_addr"] for a in r["alphabet"]]
        assert len(set(lines)) == len(lines) >= lift.MIN_K
        assert all(b - a >= 128 for a, b in zip(sorted(lines), sorted(lines)[1:]))   # never buddy lines
        assert not r["needs_page0"]


def test_pointer_alphabet_is_value_plus_displacement():
    r = lift.lift_text((CTL / "pos_load_chase.s").read_text())
    assert all(a["line_addr"] == a["value"] - 24 for a in r["alphabet"])   # movq -24(%rcx)


def _proc(jid, phase, test, rep, correct, K=64, n=32):
    sec = list(range(n))
    best = [s if i < correct else (s + 1) % K for i, s in enumerate(sec)]
    return {"id": jid, "phase": phase, "rep": rep, "test": test, "gadget": jid, "seed": rep, "calib_ok": 1,
            "speculation_off": "none", "pinned": 1, "mapped": 1, "floor": 4, "bytes": n, "values": K,
            "secret": sec, "best": best, "best_hits": [50] * n, "second_hits": [0] * n}


def test_report_scores_leak_safe_broken():
    V = report.harness_verdicts()
    runs = []
    for rep in range(1, 6):
        runs += [_proc("p", "controls", 2, rep, 32), _proc("p", "controls", 1, rep, 0),
                 _proc("n", "controls", 2, rep, 0), _proc("n", "controls", 1, rep, 0),
                 _proc("b", "controls", 2, rep, 32), _proc("b", "controls", 1, rep, 32)]
    tv = report.score([], runs, V)
    assert report.sample(tv["p"], "controls", True, False, V)[0] == "leak"
    assert report.sample(tv["n"], "controls", True, False, V)[0] == "safe"
    assert report.sample(tv["n"], "controls", False, False, V)[0] == "abstain"
    assert report.sample(tv["b"], "controls", True, False, V)[0] == "broken"
    assert report.sample(tv["n"], "controls", True, True, V)[0] == "broken"   # lift says broken


def test_controls_registry_matches_files():
    reg = json.loads((CTL / "controls.json").read_text())
    assert {r["role"] for r in reg} == {"positive", "negative", "broken"}
    for r in reg:
        assert Path(r["file"]).exists() and Path(r["source"]).exists()
