"""Non-PHT round 1 audit (oracle/audit/run_classes.py): class mapping, control
classification, and the flake re-run form of sources.revizor_cells, on synthetic data."""
import hashlib
import json

import pytest

from oracle.audit import rules as R
from oracle.audit.run_classes import (combined_vote, control_and_sample_rows, has_conditional_branch,
                                      mechanism)
from oracle.audit.sources import VerdictRecord, revizor_cells

REVIZOR_NO_BRANCH = """.intel_syntax noprefix
.section .data.main
.function_0:
.bb_0.0:
.macro.measurement_start: nop qword ptr [rax + 0xff]
and rdi, 0b1111111111111 # instrumentation
add dword ptr [r14 + rdi], ebx
lock bts word ptr [r14 + rax], 5
cmovnp di, bx
jmp .bb_0.1
.bb_0.1:
.macro.measurement_end: nop qword ptr [rax + 0xff]
"""


def test_conditional_branch_detection():
    assert not has_conditional_branch(REVIZOR_NO_BRANCH)
    assert has_conditional_branch(REVIZOR_NO_BRANCH.replace("jmp .bb_0.1", "jnbe .bb_0.1"))
    assert has_conditional_branch(".bb_0.0: jz .bb_0.1\n")            # label and jcc on one line
    assert has_conditional_branch("  rep loop .x\n") and has_conditional_branch("jrcxz .x\n")
    assert has_conditional_branch("\tjne\t.L3\n")                     # AT&T
    assert not has_conditional_branch("jmpq *%rax\n# jne in a comment\ncall foo ; je\n")


def test_mechanism_mapping():
    assert mechanism("L1TF") == "L1TF"
    assert mechanism("MDS") == "stale_data_assist_forwarding"
    assert mechanism("SPECTRE_V4", REVIZOR_NO_BRANCH) == "unknown_mechanism"
    assert mechanism("SPECTRE_V4", "jl .bb_0.1\n") == "PHT"
    assert mechanism("SPECTRE_V4", revizor_program=False) == "store_bypass"
    assert mechanism("SPECTRE_V2") == "branch_target_injection"
    assert mechanism("SPECTRE_RSB") == "return_misprediction"
    assert mechanism("RETBLEED") == "RETBLEED"
    with pytest.raises(ValueError):
        mechanism("SPECTRE_V4")                 # a Revizor V4 program needs its text
    for m in ("L1TF", "stale_data_assist_forwarding", "unknown_mechanism"):
        assert R.ROUND1_VOTERS[m] == ("revizor",)
    # tier C is the ceiling with Revizor alone
    assert R.primary({"revizor": "model_leak", "broken_check": "safe"}, "unknown_mechanism").bucket == R.B_SINGLE


def test_combined_vote_return_misprediction_never_safe():
    assert combined_vote("return_misprediction", R.SAFE) == R.ABSTAIN
    assert combined_vote("return_misprediction", R.MODEL_LEAK) == R.MODEL_LEAK
    assert combined_vote("branch_target_injection", R.SAFE) == R.SAFE


def _loc(tmp_path, rel, text):
    p = tmp_path / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return {"kind": "archive", "path": rel, "sha256": hashlib.sha256(text.encode()).hexdigest()}


def test_control_classification(tmp_path):
    reg = [
        {"id": "revizor/SPECTRE_V4/violation-1-1/original", "role": "positive", "class": "SPECTRE_V4",
         "location": _loc(tmp_path, "a/original/program.asm", REVIZOR_NO_BRANCH)},
        {"id": "revizor/SPECTRE_V4/violation-1-2/original", "role": "positive", "class": "SPECTRE_V4",
         "location": _loc(tmp_path, "b/original/program.asm", "jb .x\n")},
        {"id": "revizor/MDS/violation-2-1/fence_all", "role": "negative", "class": "MDS",
         "location": _loc(tmp_path, "c/fence_all/program.asm", REVIZOR_NO_BRANCH)},
        {"id": "revizor/SPECTRE_V1/violation-3-1/original", "role": "positive", "class": "SPECTRE_V1",
         "location": _loc(tmp_path, "d/original/program.asm", "jb .x\n")},
        {"id": "own/V4-1", "role": "positive", "class": "SPECTRE_V4", "location": {}},
        {"id": "revizor_upstream/spectre_ret/orig", "role": "positive", "class": "SPECTRE_RSB", "location": {}},
    ]
    matrix = [
        {"id": "conformance/V4-1", "set": "conformance", "class": "SPECTRE_V4", "control_id": "own/V4-1",
         "expected": "leak", "cells": {"harness": {"verdict": "leak", "why": "recovered"},
                                       "harness_mitoff": {"verdict": "abstain"},
                                       "spectector_combined": {"verdict": "leak"}}},
        {"id": "revizor_upstream/spectre_ret/orig", "set": "revizor_upstream", "class": "SPECTRE_RSB",
         "control_id": "revizor_upstream/spectre_ret/orig", "expected": "leak",
         "cells": {"harness": {"verdict": "out_of_model"}, "spectector_combined": {"verdict": "abstain", "why": "x"}}},
        {"id": "revizor/MDS/violation-2-1/fence_all", "set": "revizor", "class": "MDS",
         "control_id": "revizor/MDS/violation-2-1/fence_all", "cells": {}},
    ]
    cells = {("violation-1-1", "original"): VerdictRecord("revizor", "model_leak", ["10 of 10"], meta={"phase": "s"}),
             ("violation-2-1", "fence_all"): VerdictRecord("revizor", "safe", ["0 of 10"], meta={"phase": "c"})}
    broken = {"conformance/V4-1": {"verdict": "not_broken"}}
    rows = {r["id"]: r for r in control_and_sample_rows(reg, matrix, cells, str(tmp_path), broken)}
    assert set(rows) == {"revizor/SPECTRE_V4/violation-1-1/original", "revizor/SPECTRE_V4/violation-1-2/original",
                         "revizor/MDS/violation-2-1/fence_all", "own/V4-1", "revizor_upstream/spectre_ret/orig"}
    a = rows["revizor/SPECTRE_V4/violation-1-1/original"]
    assert a["mechanism"] == "unknown_mechanism" and a["verdicts"]["revizor"] == "model_leak"
    assert rows["revizor/SPECTRE_V4/violation-1-2/original"]["mechanism"] == "PHT"
    assert "revizor" not in rows["revizor/SPECTRE_V4/violation-1-2/original"]["verdicts"]   # uncovered
    assert rows["revizor/MDS/violation-2-1/fence_all"]["mechanism"] == "stale_data_assist_forwarding"
    sb = rows["own/V4-1"]
    assert sb["mechanism"] == "store_bypass" and sb["verdicts"]["harness"] == "leak"
    assert sb["verdicts"]["broken_check"] == "safe" and "harness_mitoff" not in sb["verdicts"]
    assert R.primary(sb["verdicts"], sb["mechanism"]).bucket == R.B_LEAK
    up = rows["revizor_upstream/spectre_ret/orig"]
    assert up["mechanism"] == "return_misprediction" and "revizor" not in up["verdicts"]
    assert R.control_outcome("positive", R.primary(up["verdicts"], up["mechanism"])) == "uncovered"
    # a registry file that is not the archived one aborts
    (tmp_path / "a/original/program.asm").write_text("changed")
    with pytest.raises(SystemExit):
        control_and_sample_rows(reg, matrix, cells, str(tmp_path), broken)


def _write(d, name, rows):
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_revizor_cells_flake_form(tmp_path):
    """The flake re-run's own 10 SMT-on replays are the 10; SMT-off runs are ignored."""
    plan = [{"cell": i, "group": f"revizor_mds_violation-9-{i}", "variant": "original", "cls": "MDS",
             "prior_runs": ["violation"] * 3} for i in range(4)]
    runs = []
    for i, outs in enumerate([["violation"] * 10, ["none"] * 10, ["none"] * 9 + ["violation"], ["none"] * 5]):
        runs += [{"arm": "smt_on", "rep": k, "cell": i, "outcome": o, "effective_cls": 100.0} for k, o in enumerate(outs)]
    runs += [{"arm": "smt_off", "rep": k, "cell": 1, "outcome": "violation"} for k in range(5)]
    env = [{"arm": "smt_on", "rep": k, "boot": "b1"} for k in range(10)] + \
          [{"arm": "smt_off", "rep": k, "boot": "b1"} for k in range(5)]
    _write(tmp_path, "plan.jsonl", plan)
    _write(tmp_path, "runs.jsonl", runs)
    _write(tmp_path, "env.jsonl", env)
    c = revizor_cells(tmp_path, tmp_path / "none.json", tmp_path / "none.jsonl", phases=("",), recorded=0, arm="smt_on")
    assert c[("violation-9-0", "original")].verdict == "model_leak"
    assert c[("violation-9-1", "original")].verdict == "safe"           # cell 0 violated in boot b1
    assert c[("violation-9-2", "original")].verdict == "flaky" and c[("violation-9-2", "original")].meta["split"] == 1
    assert ("violation-9-3", "original") not in c                       # 5 replays: uncovered
    # with the 3 recorded runs counted (the top-up form), cell 1 would have 13 outcomes and a split
    c3 = revizor_cells(tmp_path, tmp_path / "none.json", tmp_path / "none.jsonl", phases=("",), arm="smt_on")
    assert c3[("violation-9-1", "original")].verdict == "flaky"
