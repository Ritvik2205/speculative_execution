"""The final test's arithmetic, with made-up scores. No model is loaded and no real score is read."""
import random

import pytest

from v59 import build as B
from v59.detect import final as F

pytestmark = pytest.mark.skipif(not (B.OUT / "train.jsonl").exists(), reason="v59 rows are not built")


@pytest.fixture(scope="module")
def fam():
    return F.family_items()


def dets(fam, mix, new):
    rng = random.Random(0)
    noise = lambda: [{r["id"]: rng.random() for r in fam + mix} for _ in range(3)]
    tie = [{r["id"]: 0.5 for r in fam + mix}] * 3
    return {F.NEW: new, F.OLD: noise(), F.RIVAL: tie}


def test_the_registered_set(fam):
    assert len({r["function"] for r in fam}) == 38 and len({r["group"] for r in fam}) == 29 and len({r["package"] for r in fam}) == 14
    c = F.comparisons(fam)
    assert len({f for f, _, _ in c["chain"]}) == 24
    group = {r["function"]: r["group"] for r in fam}
    assert len({group[f] for f, _, _ in c["chain"]}) == 21
    assert not any("gsl:spmatrix_short_scatter" in a and a.endswith("fence_post") for _, a, _ in c["late"])     # no label


def test_perfect_blind_and_inverted_detectors(fam):
    mix = [{"id": f"mix/{i}", "package": "p", "sequence": []} for i in range(500)]
    gold = {r["id"]: float(r["gold"] == "LEAK") for r in fam} | {r["id"]: 0.0 for r in mix}
    r = F.evaluate(dets(fam, mix, [gold] * 3), fam, mix)
    assert r["conditions"]["all"] and r["found"][F.NEW]["count"] == 38 and r["views"]["chain"][F.NEW]["acc"] == 1
    r = F.evaluate(dets(fam, mix, [{k: 0.5 for k in gold}] * 3), fam, mix)
    assert not r["conditions"]["a"] and not r["conditions"]["c"] and r["views"]["chain"][F.NEW]["acc"] == 0.5 and r["found"][F.NEW]["count"] == 0
    r = F.evaluate(dets(fam, mix, [{k: -v for k, v in gold.items()}] * 3), fam, mix)
    assert r["views"]["late"][F.NEW]["acc"] == 0 and not r["conditions"]["all"]
    assert "does not pass" in F.render({"all": r, "without isl": F.evaluate(dets(fam, mix, [gold] * 3), F.without("isl", fam), mix)})


def test_one_percent_cut():
    neg = [str(i) for i in range(1000)]
    s = {str(i): i / 1000 for i in range(1000)} | {"a": 0.9895, "b": 0.9885}
    assert list(F.found([s], ["a", "b"], neg)) == [1.0, 0.0]          # ten of 1,000 lie above 0.989
