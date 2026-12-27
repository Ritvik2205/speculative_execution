"""The built v58 rows against the programs that ran. Needs oracle/build/v58 (not committed) and the archives."""
import re
import subprocess
import tempfile
from pathlib import Path

import pytest

from oracle.archleak import tainted as T
from v58 import build as B
from v58 import text

pytestmark = pytest.mark.skipif(not (B.OUT / "train.jsonl").exists(), reason="v58 is not built here")
STAGE = B.GATED / "counterfactual_v1/stage_all/src"


def rows(stratum):
    return [r for s in ("train", "test") for r in B.load(B.OUT / f"{s}.jsonl") if r["stratum"] == stratum]


def code(src: str, *flags) -> bytes:
    """Bytes of .text; symbols stay relocations (zero), so names do not matter."""
    with tempfile.TemporaryDirectory() as d:
        o, b = Path(d, "o"), Path(d, "b")
        subprocess.run([f"{T.LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", *flags, "-o", str(o)],
                       input=src, text=True, check=True, capture_output=True)
        subprocess.run([f"{T.LLVM}/llvm-objcopy", "-O", "binary", "--only-section=.text", str(o), str(b)], check=True)
        return b.read_bytes()


@pytest.mark.skipif(not STAGE.exists(), reason="stage not here")
def test_template_rows_are_the_staged_programs():
    n = 0
    rs, src = [], []
    for r in rows("template"):
        _, ident, variant = r["id"].split("/")
        p = STAGE / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', ident)}.{variant}.s"
        if p.exists():
            ls = p.read_text().splitlines()
            ls = ls[ls.index("gadget:") + 1:]
            rs.append(r)
            src.append([l.split("#")[0].rstrip() for l in ls if l.split("#")[0].strip() and not re.match(r"\s*\.(?!L)", l)])
            n += 1
    assert n >= 1500 and {r["id"].split("/")[2] for r in rs} >= {"fence_load", "fence_entry", "fence_else", "twin"}
    assert [r["id"] for r, t in zip(rs, text.normalise(src)) if t != r["text"]] == []


@pytest.mark.skipif(not B.ARCHIVE.exists(), reason="Revizor archive not here")
def test_revizor_rows_have_the_bytes_of_the_archived_programs():
    asm = {}
    for d in "abc":
        for p in B.load(B.REVIZOR / d / "plan.jsonl"):
            asm[f"revizor/{B.VIOLATION.search(p['group']).group()}/{p['set']}/{p['variant']}"] = p["asm"]
    rs = rows("revizor")[::12]
    for r in rs:
        ls = (B.ARCHIVE / Path(asm[r["id"]]).relative_to("/home/ritvik")).read_text().splitlines()
        ls = [l.split("#")[0].strip() for l in ls if ".macro." not in l and not l.startswith((".section", ".intel_syntax", ".test_case_exit"))]
        a = code("\n".join([".text", *ls, ".test_case_exit:", "ret"]) + "\n", "-x86-asm-syntax=intel")
        assert a == code("\n".join([".text", *r["text"]]) + "\n"), r["id"]


def test_no_row_of_a_held_out_package_or_with_an_unverified_leak():
    for r in rows("compiled"):
        assert r["package"] not in B.HELD_PACKAGES and r["label"] == "SAFE" and r["tier"] == "assumed"
    for st in ("template", "revizor"):
        assert {r["tier"] for r in rows(st)} == {"hardware"}


def test_no_safe_row_is_another_build_of_a_function_with_a_chain():
    chained = {(r["package"], r["function"]) for r in B.load(B.FUNCS / "census.jsonl") if r.get("chains") or r.get("truncated")}
    safe = [r for s in ("train", "test", "test_mix") for r in B.load(B.OUT / f"{s}.jsonl")
            if r["stratum"] == "compiled" and r["label"] == "SAFE"]
    assert safe and not [r["id"] for r in safe if (r["package"], r["function"]) in chained]
