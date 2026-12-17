"""Post hoc analyses of PHT round 4: variant (a) must reproduce round 4."""
from pathlib import Path

import pytest

from oracle.audit import posthoc_round4 as P
from oracle.audit import rules as R

INPUT_CLASS = Path.home() / "specexec-archive/audit25/input_class.json"
pytestmark = pytest.mark.skipif(not INPUT_CLASS.exists(), reason="round 4 input-class archive not present")


@pytest.fixture(scope="module")
def computed():
    return P.compute()


def test_variant_a_reproduces_round4(computed):
    pairs, matrix, scored, results = computed
    a = results["a"]
    assert (a["verified"], a["audited"]) == (394, 7377)
    assert a["buckets"] == P.round4_buckets()
    assert {st: r["verified_pair"] for st, r in a["pairs"].items()} == {
        "counterfactual": 0, "counterfactual_pool2": 0, "injected": 23, "injected2": 88, "linux": 0,
        "linux_arm64": 0, "nofence": 0, "nofence_pool2": 1, "variants": 2, "variants_pool2": 6}
    assert a["rejection"]["rejected"]


def test_variants_touch_only_what_they_name(computed):
    pairs, matrix, scored, results = computed
    inj = {p[f"{s}_key"] for p in pairs if p["set"] in P.LABEL_SOURCE_SETS for s in ("leak", "safe")}
    for k in matrix:
        if k not in inj:                       # item 1 leaves other sets alone
            assert scored["b"][k][1].bucket == scored["a"][k][1].bucket
        assert scored["c"][k][1].bucket != R.B_LEAK or scored["c"][k][0].get("harness") != R.LEAK


def test_cluster_bootstrap_keeps_clusters_whole():
    items = [("c1", ("leak", "leak"))] * 5 + [("c2", ("leak", "safe"))] * 5
    cb = P.cluster_bootstrap(items, n_boot=200, seed=1)
    assert cb["n_clusters"] == 2
    lo, hi = cb["ci"]["raw"]
    assert {lo, hi} <= {0.0, 0.5, 1.0}        # whole clusters: only these raw values are reachable
