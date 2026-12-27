"""Two-fence variants: what is run is the function plus both fences, and v58 can rebuild that text."""
import hashlib
import json
from pathlib import Path

import pytest

from oracle.harness.func import corpus as C
from oracle.harness.func import stage_edits as E
from oracle.harness.func import stage_func as F
from v58.build import with_lines

D = Path(__file__).resolve().parents[2] / "oracle/build/v58_victims"


def test_with_lines_keeps_the_numbering_of_the_original():
    t = ["\ta", ".L:", "\tb", "\tc"]
    e = [{"before_insn": 2, "new": "y"}, {"before_insn": 1, "new": "x"}]
    assert with_lines(t, e) == with_lines(t, e[::-1]) == ["\ta", ".L:", "\tx", "\tb", "\ty", "\tc"]


@pytest.mark.skipif(not (D / "lift.jsonl").exists(), reason="local build of the victims is missing")
def test_pairs_on_a_first_set_victim():
    r = next(r for r in map(json.loads, open(D / "lift.jsonl")) if r["status"] == "wrappable" and r["function"] == "crc_step")
    text = next(f["text"] for f in map(json.loads, open(D / "functions.jsonl")) if f["id"] == r["id"])
    code = C.assemble([text])[0][0]
    _, p = F.prepare((r, text, code))
    twin = C.assemble([p["twin_text"]])[0][0]
    good, _ = E.fences(text, code, p["world"], p["flush"], twin)
    pairs, left = E.fence_pairs(text, code, p["world"], p["flush"], good)
    for kind, parts in E.PAIRS.items():
        if not all(x in good for x in parts):
            assert kind in left
            continue
        x = pairs[kind]
        built = C.assemble([with_lines(text, x["edit"])])[0][0]
        assert hashlib.sha256(built).digest() == hashlib.sha256(x["code"]).digest()
        assert [i.mnemonic for i in E.S.MD.disasm(x["code"], 0)].count("lfence") == 2
        assert x["world"]["secret_addr"] == p["world"]["secret_addr"]
    assert pairs
