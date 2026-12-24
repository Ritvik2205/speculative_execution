"""The hand-written victims: what they must not contain, and what every build must show."""
import json
import re

import pytest

from v58.victims import build as V

SRC = (V.HERE / "victims.c").read_text()
CODE = re.sub(r"/\*.*?\*/", "", SRC, flags=re.S)


def test_source_is_victim_code_without_calls():
    assert not re.search(r"fence|rdtsc|clflush|asm|volatile", CODE)
    names = set(re.findall(r"^[a-z][\w \*]*?\b(\w+)\([^;]*\) \{$", CODE, re.M))
    called = set(re.findall(r"\b(\w+)\(", CODE)) - names - {"if", "while", "for", "return", "sizeof"}
    assert len(names) >= 40 and not called


@pytest.mark.skipif(not (V.OUT / "functions.jsonl").exists(), reason="victims are not built here")
def test_builds_keep_labels_and_come_from_both_compilers():
    rows = [json.loads(l) for l in open(V.OUT / "functions.jsonl")]
    assert {r["compiler"] for r in rows} == {"gcc", "clang"} and len({r["id"] for r in rows}) == len(rows)
    for r in rows:
        labels = {l[:-1] for l in r["text"] if l.endswith(":")}
        targets = {m.group(1) for l in r["text"] if (m := re.match(r"\s*j\w+\s+(\S+)$", l))}
        assert targets and targets <= labels, r["id"]
        assert not r["calls"], r["id"]
