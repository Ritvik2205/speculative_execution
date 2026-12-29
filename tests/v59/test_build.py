"""The v59 builder: edits, useless fences, the source item, and what may not be in the files."""
import collections
import json
import random

import pytest

from v58 import build as B58
from v59 import build as B

T = ["\tendbr64", "\tmovq\t(%rsi), %rax", "\tcmpq\t%rax, %rdi", "\tjae\t.L0", "\tmovzbl\t(%rdx,%rdi), %eax",
     "\tmovzbl\t(%rcx,%rax), %eax", ".L0:", "\tretq"]
built = pytest.mark.skipif(not (B.OUT / "train.jsonl").exists(), reason="v59 rows are not built")


def test_apply_replaces_one_instruction_and_checks_the_old_one():
    e = {"insn": 5, "old": "movzbl\t(%rcx,%rax), %eax", "new": "movzbl\t(%rcx,%rdi), %eax"}
    out = B.apply(T, e)
    assert [i for i, (a, b) in enumerate(zip(T, out)) if a != b] == [5] and out[5] == "\tmovzbl\t(%rcx,%rdi), %eax"
    with pytest.raises(ValueError):
        B.apply(T, {**e, "insn": 4})
    assert B.apply(T, {"before_insn": 1, "new": "lfence"})[1] == "\tlfence"


def test_useless_fence_places():
    p = B.places(T, random.Random(0))
    assert p == {"fence_pre": [4], "fence_entry": [1], "fence_load": [1], "fence_mid": [5], "fence_post": [7], "fence_else": [7],
                 "twin": [5], "fence_entry_mid": [1, 5], "fence_entry_post": [1, 7]}
    r = {"id": "x", "text": T, "kind": "ordinary"}
    two = B.with_useless_fence(r, {"fence_entry_mid": 1}, random.Random(0))
    assert [i for i, l in enumerate(two["text"]) if "lfence" in l] == [1, 6]
    assert [l for l in two["text"] if "lfence" not in l] == T == r["text"]


def test_source_alone():
    row = lambda st, lab: {"stratum": st, "label": lab}
    even = [row("authored", "LEAK"), row("authored", "SAFE")]
    assert B.source_alone(even, even) == 0.5
    told = even + [row("compiled", "SAFE")] * 9
    assert B.source_alone(told, told) == pytest.approx(0.95)
    assert B.most(even, [row("compiled", "SAFE")] * 9) == 1          # one more SAFE row: 0.75
    real = told + [row("real", "LEAK")]
    assert B.source_alone(real, real) < 0.95                          # a leaking real function counts as compiled


@built
def test_nothing_of_the_final_test_or_of_validation_only_sources():
    tr, te = (B58.load(B.OUT / f"{s}.jsonl") for s in ("train", "test"))
    test_ids = set(B.real_functions("test"))
    assert len(test_ids) == 38 and len(B.real_functions("train")) == 12
    assert not any(r["id"].split("/")[1] in test_ids for r in tr + te if r["stratum"] == "real")
    assert not any(r["stratum"] == "real" for r in te)
    assert not {r["cluster"] for r in tr} & {r["cluster"] for r in te}
    assert len({r["id"] for r in tr + te}) == len(tr + te)
    old = {r["id"]: r["split"] for f in ("train", "test") for r in B58.load(B58.OUT / f"{f}.jsonl")}
    assert all(old.get(r["id"], r["split"]) == r["split"] for r in tr + te)


@built
def test_every_v58_row_outside_compiled_is_kept_and_every_verified_cut_is_in():
    tr, te = (B58.load(B.OUT / f"{s}.jsonl") for s in ("train", "test"))
    have = {r["id"] for r in tr + te}
    assert all(r["id"] in have for f in ("train", "test") for r in B58.load(B58.OUT / f"{f}.jsonl") if r["stratum"] != "compiled")
    n = collections.Counter(r["kind"] for r in tr + te if r["stratum"] == "authored" and r["kind"] in (*B.CUTS, "rewire_off"))
    want = collections.Counter(k for d, f in B.AUTHORED_RUNS for x in json.loads((d / f).read_text())["families"] if x["counts"]
                               for k, v in x["labels"].items() if v in ("safe", "leak") and d.name.endswith("cuts_v1") | (k == "cut_chain"))
    assert n == want


@built
def test_the_near_duplicate_filter_sees_a_planted_copy():
    f = next(iter(B.real_functions("test").values()))
    t = B58.text.normalise([f["text"]])[0]
    assert B58.twins_of([{"id": "copy", "text": t + ["\tnop"]}], [{"text": t}])


@built
def test_useless_fences_copy_the_shares_of_the_other_sources():
    tr = B58.load(B.OUT / "train.jsonl")
    a = collections.Counter(r["place"] for r in tr if "place" in r)
    b = collections.Counter(r["kind"] for r in tr if r["stratum"] in ("template", "authored") and B.used(r) and B.fenced(r))
    assert set(a) == set(b)
    assert max(abs(a[k] / sum(a.values()) - b[k] / sum(b.values())) for k in b) < 0.08
