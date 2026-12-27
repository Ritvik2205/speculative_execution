"""The hand-written victims: what they must not contain, and what every build must show."""
import json
import re

import pytest

from v58.victims import build as V

SETS = ("victims", "victims2")
HELPERS = {"log_event", "report", "lock", "unlock", "emit", "grow", "notify", "release"}
out = lambda s: V.V58.parent / f"oracle/build/v58_{s}/functions.jsonl"


@pytest.mark.parametrize("which", SETS)
def test_source_is_victim_code(which):
    """The first set makes no calls; the second only calls helpers it does not define."""
    CODE = re.sub(r"/\*.*?\*/", "", (V.V58 / which / "victims.c").read_text(), flags=re.S)
    assert not re.search(r"fence|rdtsc|clflush|asm|volatile", CODE)
    names = set(re.findall(r"^[a-z][\w \*]*?\b(\w+)\([^;]*\) \{$", CODE, re.M))
    called = set(re.findall(r"\b(\w+)\(", CODE)) - names - {"if", "while", "for", "return", "sizeof"}
    assert len(names) >= 40 and called == (HELPERS if which == "victims2" else set())


@pytest.mark.parametrize("which", SETS)
def test_builds_keep_labels_and_come_from_both_compilers(which):
    if not out(which).exists():
        pytest.skip("victims are not built here")
    rows = [json.loads(l) for l in open(out(which))]
    assert {r["compiler"] for r in rows} == {"gcc", "clang"} and len({r["id"] for r in rows}) == len(rows)
    for r in rows:
        labels = {l[:-1] for l in r["text"] if l.endswith(":")}
        targets = {m.group(1) for l in r["text"] if (m := re.match(r"\s*j\w+\s+(\S+)$", l))}
        assert targets and targets <= labels, r["id"]
        assert bool(r["calls"]) == (which == "victims2"), r["id"]
