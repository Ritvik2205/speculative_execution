"""Non-PHT label top-up sampler (oracle/revizor/scripts/class_topup.py) on synthetic data."""
import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "oracle", "revizor", "scripts"))
import class_topup as ct  # noqa: E402

KINDS = ("entry|fence_all", "tail|twin", "cf_fencepass|cf_nonleak")


def world(n_groups=60):
    """Pairs of three classes over two files; entry/tail/fence_all/twin/cf cells per group.
    Within a group, entry|fence_all and tail|twin share no program, so the only sharing is
    the deliberate duplicate added below."""
    pairs, cells = [], []
    for cls in ct.CLASSES:
        for g in range(n_groups):
            grp = f"violation-{ct.CLASSES.index(cls)}{g:05d}-000000"
            f = "pairs_hw.jsonl" if g % 3 else "pairs_hw_pool2.jsonl"
            for kind in KINDS:
                pairs.append({"file": f, "pair_id": f"{cls}_{g}_{kind}", "kind": kind, "cls": cls, "group": grp,
                              "sides": dict(zip(("leak", "safe"), kind.split("|")))})
            for v in ("entry", "tail", "fence_all", "twin", "cf_fencepass", "cf_nonleak"):
                cells.append({"set": "rvzr_hwlabel", "group": f"revizor_{cls.lower()}_{grp}", "cls": cls,
                              "variant": v, "asm": f"/home/ritvik/x/{cls}/{grp}/{v}/program.asm",
                              "asm_sha256": f"sha-{cls}-{grp}-{v}", "src_dir": f"/home/ritvik/src/{grp}",
                              "src_in_archive": True, "prior_runs": ["violation"] * 3, "prior": "vulnerable"})
    return pairs, ct.cell_index(cells)


def registry():
    return [{"id": "revizor/L1TF/violation-000000-000000/original", "role": "positive"},
            {"id": "revizor/L1TF/violation-000000-000000/fence_all", "role": "negative"},
            {"id": "revizor/MDS/violation-100001-000000/tail", "role": "positive"},
            {"id": "revizor/SPECTRE_V1/violation-000000-000000/original", "role": "positive"},
            {"id": "own/V4-1", "role": "positive"}]


def test_deterministic_and_per_class_count():
    pairs, idx = world()
    reg = [r for r in registry() if "original" not in r["id"]]
    a = ct.draw(pairs, idx, {}, reg, k=50)
    b = ct.draw(pairs, idx, {}, reg, k=50)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    for cls in ct.CLASSES:
        assert a[1]["per_class"][cls]["sample_pairs"] == 50
        assert a[1]["per_class"][cls]["population_pairs"] == 180
        # every (file, kind) stratum gets at least one pair
        assert len(a[1]["per_class"][cls]["sample_by_stratum"]) == 6
    c = ct.draw(pairs, idx, {}, reg, seed=1, k=50)
    assert c[1]["per_class"]["L1TF"]["sample_pair_ids"] != a[1]["per_class"]["L1TF"]["sample_pair_ids"]


def test_programs_deduplicated_by_sha():
    pairs, idx = world(n_groups=4)
    # a second pair sharing both programs of an existing pair
    dup = dict(pairs[0], pair_id="dup", file="pairs_hw_pool2.jsonl")
    phases, meta = ct.draw(pairs + [dup], idx, {}, [], k=1000)
    shas = [c["asm_sha256"] for c in phases["s"]]
    assert len(shas) == len(set(shas))
    assert meta["per_class"]["L1TF"]["sample_pairs"] == 13
    assert meta["per_class"]["L1TF"]["sample_programs"] == 4 * 6


def test_flake_covered_programs_are_skipped_and_recorded():
    pairs, idx = world(n_groups=4)
    cov_sha = idx[("violation-000000-000000", "entry")]["asm_sha256"]
    covered = {cov_sha: {"cell": 7}}
    phases, meta = ct.draw(pairs, idx, covered, [], k=1000)
    assert cov_sha not in {c["asm_sha256"] for c in phases["s"]}
    assert meta["per_class"]["L1TF"]["covered_by_flake_rerun"] == 1
    assert meta["per_class"]["L1TF"]["new_programs_phase_s"] == 4 * 6 - 1
    assert meta["estimated_hours"]["s"] == round(len(phases["s"]) * 7 * 95 / 3600, 1)


def test_phase_c_takes_only_non_v1_controls_not_already_run():
    pairs, idx = world(n_groups=4)
    # L1TF original 000000: in phase s (whole population drawn); fence_all covered by the flake re-run
    fa = idx[("violation-000000-000000", "fence_all")]["asm_sha256"]
    pairs_small = [p for p in pairs if p["cls"] != "L1TF"]
    with pytest.raises(SystemExit):           # the L1TF control's "original" has no archived cell
        ct.draw(pairs_small, idx, {fa: {}}, registry(), k=1000)
    reg = [r for r in registry() if not r["id"].endswith("/original")]
    phases, meta = ct.draw(pairs_small, idx, {fa: {}}, reg, k=1000)
    assert meta["controls_covered_by_flake_rerun"] == ["revizor/L1TF/violation-000000-000000/fence_all"]
    # the MDS tail control is already in phase s; the V1 and own controls are not Revizor non-V1 programs
    assert phases["c"] == []
    phases, meta = ct.draw([p for p in pairs if p["cls"] == "SPECTRE_V4"], idx, {}, reg, k=1000)
    assert [c["control"] for c in phases["c"]] == ["revizor/L1TF/violation-000000-000000/fence_all",
                                                   "revizor/MDS/violation-100001-000000/tail"]
    assert phases["c"][0]["role"] == "negative" and phases["c"][0]["arms"] == ["smt_on"]


def test_missing_cell_aborts():
    pairs, idx = world(n_groups=2)
    del idx[("violation-000000-000000", "twin")]
    with pytest.raises(SystemExit):
        ct.draw(pairs, idx, {}, [], k=10)


def test_archive_src_maps_speculative_execution_prefix(tmp_path):
    d = tmp_path / "rvzr_runs" / "baseline" / "L1TF" / "v1"
    d.mkdir(parents=True)
    (d / "reproduce.yaml").write_text("x")
    (d / "input_0000.bin").write_bytes(b"")
    assert ct.archive_src("/home/ritvik/speculative_execution/rvzr_runs/baseline/L1TF/v1", str(tmp_path)) \
        == "rvzr_runs/baseline/L1TF/v1"
    assert ct.archive_src("/home/ritvik/rvzr_runs/baseline/L1TF/v1", str(tmp_path)) == "rvzr_runs/baseline/L1TF/v1"
    assert ct.archive_src("/home/ritvik/rvzr_runs/none", str(tmp_path)) is None
