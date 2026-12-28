"""Data files, baselines, reference and report of v58/detect. No model is trained on v58 rows here."""
import collections

import numpy as np
import pytest

from v58.build import OUT
from v58.detect import analysis, baselines, data, report

pytestmark = pytest.mark.skipif(not (OUT / "train.jsonl").exists(), reason="v58 rows are not built")


@pytest.fixture(scope="module")
def train():
    return data.rows("train")


def test_rows_are_the_registered_ones(train):
    assert collections.Counter(r["label"] for r in train) == {"LEAK": 1275, "SAFE": 3885}
    assert not any(r["kind"] == "mask_wide" for r in train)


def test_validation_is_whole_clusters_of_every_stratum(train):
    for s in data.SEEDS:
        val = data.val_clusters(train, s)
        assert val == data.val_clusters(list(reversed(train)), s)
        v = [r for r in train if r["cluster"] in val]
        assert {r["stratum"] for r in v} == {"template", "revizor", "authored", "compiled"}
        assert {r["label"] for r in v} == {"LEAK", "SAFE"}
    assert len({frozenset(data.val_clusters(train, s)) for s in data.SEEDS}) == 10


def test_pairs_have_equal_opcodes_and_one_family(train):
    for p in data.pairs(train):
        assert p["leak_id"].rsplit("/", 1)[0] == p["safe_id"].rsplit("/", 1)[0]
        assert baselines.counts(p["leak"]) == baselines.counts(p["safe"])
        assert p["leak"] != p["safe"]


def test_files_keep_test_and_validation_out_of_training():
    if not (data.DIR / "train_s0.jsonl").exists():
        pytest.skip("not exported")
    from v58.build import load
    held = {r["cluster"] for r in data.rows("test")}
    for s in data.SEEDS:
        t, v, p = (load(data.DIR / f"{k}_s{s}.jsonl") for k in ("train", "val", "pairs"))
        g = [{r["group"] for r in x} for x in (t, v, p)]
        assert not g[0] & g[1] and not g[2] & g[1] and g[2] <= g[0] and not (g[0] | g[1]) & held
        assert len(t) + len(v) == 5160
        assert [r["label"] for r in p] == ["LEAK", "SAFE"] * (len(p) // 2)


def test_fence_place():
    seq = ["\tcmpq\t(%rsi), %rdi", "\tjae\t.L0", "\tlfence", "\tmovzbl\t(%rdx,%rdi), %eax", ".L0:", "\tretq"]
    assert baselines.fence_place(seq) == {"first fence index": 2, "last fence index": 2, "fence to conditional jump": 1}
    assert baselines.fence_place([l for l in seq if "fence" not in l])["fence to conditional jump"] == -1
    assert not any(".L0" in k for k in baselines.counts(seq))


VICTIM = ["\tmovq\t(%rsi), %rax", "\tcmpq\t%rax, %rdi", "\tjae\t.L0", "\tmovzbl\t(%rdx,%rdi), %eax", "\tshlq\t$9, %rax",
          "\tmovzbl\t(%rcx,%rax), %eax", ".L0:", "\tretq"]


@pytest.mark.parametrize("at, open_", [(0, 1), (1, 0), (2, 0), (3, 0), (5, 0), (6, 1), (7, 1)])
def test_reference_closes_the_window_between_bound_and_transmit(at, open_):
    assert analysis._batch([VICTIM[:at] + ["\tlfence"] + VICTIM[at:]]) == [open_]


def test_reference_without_fence_and_without_chain():
    assert analysis._batch([VICTIM, VICTIM[:3] + VICTIM[6:]]) == [1, 0]


def test_auroc_and_threshold():
    r = np.random.default_rng(0)
    a, b = r.integers(0, 5, 40), r.integers(0, 5, 60)
    assert report.auroc(a, b) == pytest.approx(np.mean([report.outcome(x, y) for x in a for y in b]))
    assert report.threshold([(0.1, False), (0.4, False), (0.6, True), (0.9, True)]) == 0.6


def _fake(kind):
    """20 functions, one late and one early pair each; scores per detector."""
    P = [{"kind": v, "base": f"f{i}", "leak_id": f"{i}{v}L", "safe_id": f"{i}{v}S"} for i in range(20) for v in ("late", "early")]
    key = lambda p, s: p[s + "_id"]
    right = {k: float(k.endswith("L")) for p in P for k in (p["leak_id"], p["safe_id"])}
    late = {k: (float(k.endswith("L")) if "late" in k else float(k.endswith("S"))) for k in right}
    dets = {report.PRIMARY: [{"good": right, "late only": late}[kind]], report.RIVAL: [late]}
    rules = {"later": [(1.0, 0.0) if p["kind"] == "late" else (0.0, 1.0) for p in P]}
    return report.main_test(dets, rules, P, key)[report.PRIMARY]["conditions"]


def test_main_test_conditions():
    assert _fake("good")["all"]
    c = _fake("late only")
    assert (c["a"], c["b"], c["c"], c["all"]) == (False, False, False, False)


def test_balanced_accuracy_of_the_trainer():
    from v54.train_gine_v38 import balanced_accuracy
    assert balanced_accuracy([0, 0, 0, 0], [0, 0, 0, 1]) == 0.5
    assert balanced_accuracy([0, 0, 1, 1], [0, 0, 0, 1]) == pytest.approx((2 / 3 + 1) / 2)
