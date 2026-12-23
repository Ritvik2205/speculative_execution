"""Edits and offsets of whole functions (func-edits@1) and their scorer."""
import shutil

import pytest

pytest.importorskip("unicorn")
from oracle.archleak import tainted as T
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.func import score_edits as SE
from oracle.harness.func import stage_edits as E
from oracle.harness.pointer import report as R

from test_stage_func import V1, _run

pytestmark = pytest.mark.skipif(not shutil.which(f"{T.LLVM}/llvm-mc"), reason="needs llvm-mc")


@pytest.fixture(scope="module")
def fam():
    from oracle.harness.func import census as S
    text, _ = C.victim(V1.splitlines(), "f")
    code = C.assemble([text])[0][0]
    ch, st = S.chains(code)
    r = {"id": "t", **L.lift(code, ch, st["pointers"])}
    return code, E.prepare((r, text, list(range(0, 64, 8)), True))


def test_fences_land_where_they_say(fam):
    code, p = fam
    pcs = E.pcs_of(code)
    w = p["parent"]["body"]["world"]
    v = p["variants"]
    assert v["fence_mid"]["edit"]["before_insn"] == pcs.index(w["transmit_pc"])
    assert v["fence_post"]["edit"]["before_insn"] == pcs.index(w["transmit_pc"]) + 1
    for k in ("fence_pre", "fence_mid", "fence_post"):
        c = v[k]["code"]
        q = E.pcs_of(c)
        assert c[q[v[k]["edit"]["before_insn"]]:][:3] == b"\x0f\xae\xe8" and len(q) == len(pcs) + 1


def test_correct_mask_hides_the_secret_and_wrong_ones_do_not(fam):
    _, p = fam
    ok, wide = p["variants"]["mask_ok"], p["variants"]["mask_wide"]
    assert CW.check(ok["code"], ok["world"]) == "planted value does not map to its line alone"
    assert CW.check(wide["code"], wide["world"]) == "ok"
    assert ok["edit"]["new"].split(",")[1] == wide["edit"]["new"].split(",")[1]
    if "mask_reg" in p["variants"]:
        reg = p["variants"]["mask_reg"]
        assert CW.check(reg["code"], reg["world"]) == "ok"
        assert reg["edit"]["new"].split(",")[0] == ok["edit"]["new"].split(",")[0]


def test_offsets_move_the_bound(fam):
    _, p = fam
    first = {d: q["flush"][0][0] for d, q in p["offsets"].items()}
    assert 0 in first and all(a == first[0] + d for d, a in first.items())
    assert {q["shared_line"] for q in p["offsets"].values()} == {True, False}


@pytest.mark.parametrize("parent,hits,label,contrasts", [
    (1, {"fence_post", "mask_wide"}, {"fence_post": "leak", "fence_pre": "safe", "mask_wide": "leak", "mask_ok": "safe"}, 3),
    (1, set(), {"fence_post": "no_leak_seen", "fence_pre": "safe", "mask_wide": "no_leak_seen", "mask_ok": "safe"}, 0),
    (0, {"fence_post"}, {}, 0)])
def test_scorer(parent, hits, label, contrasts):
    ctl = {"role": "positive", "expected": "leak", "control_kind": "load", "transmit_kind": "load"}
    jobs = [{"id": R.POSCTL["load"], **ctl}]
    vs = ["body", "twin", "fence_pre", "fence_post", "mask_ok", "mask_wide", "off0_body", "off0_twin"]
    jobs += [{"id": v, "variant": v, "role": None, "function_id": "f", "transmit_kind": "load", "distinct": "p:f",
              "package": "p", "opt": "-O2", "calls": 0} for v in vs]
    hit = hits | ({"body"} if parent else set()) | {"off0_body"}
    runs = []
    for rep in range(10):
        for t in (2, 1):
            runs += [_run(R.POSCTL["load"], ph, t, t == 2, rep) for ph in ("posctl_start", "controls", "posctl_end")]
            runs += [_run(v, "programs", t, v in hit and t == 2, rep) for v in vs]
    res = SE.score(jobs, runs, R.harness_verdicts())
    f, = res["families"]
    assert f["labels"] == label and len(f["contrasts"]) == contrasts and f["counts"] == bool(parent)
    assert res["offsets"][0]["result"] == "leak" and res["offsets"][0]["moved_version_leaked"] == bool(parent)
    assert f"Part A: {parent} of 1" in SE.table(res)


def test_window_reaches_the_transmit_after_the_access():
    """In a loop the transmit's instruction also runs before the access; a fence there is inside the window."""
    w = {"bound_pc": 1, "bound_occurrence": 1, "access_pc": 5, "transmit_pc": 3}
    tr = [("pc", 0), ("r", 64, 4), ("pc", 1), ("pc", 3), ("pc", 4), ("pc", 5), ("pc", 3), ("pc", 4)]
    assert E.fence_in_window(tr, w, [(64, 4)], 4)
    assert not E.fence_in_window(tr[:5] + [("pc", 5), ("pc", 3), ("pc", 9)], w, [(64, 4)], 9)


def test_early_fences_come_before_the_bound_is_read(fam):
    code, p = fam
    v, w = p["variants"], p["parent"]["body"]["world"]
    early = [k for k in E.EARLY if k in v]
    assert early
    pcs, flush = E.pcs_of(code), p["parent"]["flush"]
    for k in early:
        e = v[k]
        q = E.pcs_of(e["code"])
        assert e["edit"]["before_insn"] < pcs.index(w["bound_pc"]) and CW.check(e["code"], e["world"]) == "ok"
        tr = E.forced(L.World(e["code"]), e["world"], w["alphabet"][0]["value"])
        assert E.fence_before_bound(tr, e["world"], flush, q[e["edit"]["before_insn"]])


def test_a_fence_after_a_read_of_the_flushed_line_is_not_early():
    w = {"bound_pc": 3, "bound_occurrence": 1, "access_pc": 4, "transmit_pc": 5}
    tr = [("pc", 0), ("pc", 1), ("r", 72, 4), ("pc", 2), ("r", 64, 4), ("pc", 3), ("pc", 4), ("pc", 5), ("pc", 0)]
    assert E.fence_before_bound(tr, w, [(64, 4)], 0)             # its run after the transmit does not matter
    assert not E.fence_before_bound(tr, w, [(64, 4)], 2)         # address 72 is in the flushed line
    assert not E.fence_before_bound(tr, w, [(64, 4)], 9)         # never runs


def test_early_scorer():
    ctl = {"role": "positive", "expected": "leak", "control_kind": "load", "transmit_kind": "load"}
    vs = ["body", "twin", "fence_pre", "fence_post", "fence_load", "fence_entry"]
    jobs = [{"id": R.POSCTL["load"], **ctl}] + [{"id": v, "variant": v, "role": None, "function_id": "f", "part": "C",
            "transmit_kind": "load", "distinct": "p:f", "package": "p", "opt": "-O2", "calls": 0} for v in vs]
    runs = []
    for rep in range(10):
        for t in (2, 1):
            runs += [_run(R.POSCTL["load"], ph, t, t == 2, rep) for ph in ("posctl_start", "controls", "posctl_end")]
            runs += [_run(v, "programs", t, v in ("body", "fence_post", "fence_load") and t == 2, rep) for v in vs]
    f, = SE.score(jobs, runs, R.harness_verdicts())["families"]
    assert f["labels"]["fence_load"] == "leak" and f["labels"]["fence_entry"] == "no_leak_seen"
    assert ["fence_load", "twin"] in f["contrasts"] and f["against_prediction"] == ["fence_entry"]
