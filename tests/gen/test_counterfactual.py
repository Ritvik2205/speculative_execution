import json
from pathlib import Path

import pytest

from gen import chain as C, counterfactual as CF
from gen.synth.spectector_gadgets import render_spec_gate_tainted
from oracle.harness.pointer import fast_trace, lift as PL

A = "\t"
CHASE = [f"movq{A}(%r15), %r12", f"cmpl{A}$8, %edx", f"movq{A}(%r8), %rcx", f"movq{A}(%r12), %rsi", f"addq{A}$1, %rcx"]


@pytest.fixture(scope="module", autouse=True)
def _fast():
    fast_trace.install()


@pytest.fixture(scope="module")
def lifted():
    from oracle.harness.pointer.lift_revizor import compile_template, drop_broken_training
    asm, err = compile_template(render_spec_gate_tainted(CHASE, attacker_reg="r15"))
    assert asm, err
    r = drop_broken_training(asm, PL.lift_text(asm))
    assert r["status"] == "wrappable"
    return r


@pytest.fixture(scope="module")
def fam(lifted):
    return CF.family({"id": "t", "gated_body": CHASE, "lift": lifted})


def chain(body, lift):
    return C.analyse(body, lift)["chain"]


def test_build_many_equals_the_frozen_build_path():
    bodies = [CHASE, [f"leaq{A}8(%r15,%rax,2), %r9", f"movzbl{A}(%r9), %eax", "lfence"], [f"je{A}.Lz", ".Lz:", "nop"],
              [f"movq{A}-16(%rbp), %rax", f"andq{A}$0x30004f, %r15"]]
    assert C.build_many([(b, "r15") for b in bodies]) == [C.build(b, "r15") for b in bodies]


def test_build_many_isolates_a_bad_body():
    got = C.build_many([(CHASE, "r15"), ([f"movl{A}%rbx, %eax"], "r15"), (CHASE, "r15")])
    assert got[1] is None and got[0] == got[2] == C.build(CHASE, "r15")


def test_chain_ignores_dead_code_and_register_names(lifted):
    other = [f"xorl{A}%edi, %edi", f"movl{A}(%r15), %ebx", f"testq{A}%rax, %rax", f"movl{A}(%rbx), %r9d"]
    assert chain(CHASE, lifted) == chain(other, lifted) == "mov (A) ; T (n0)"


def test_chain_keeps_arithmetic_and_memory_steps(lifted):
    arith = [f"movq{A}(%r15), %r12", f"addq{A}$64, %r12", f"movq{A}(%r12), %rsi"]
    spill = [f"movq{A}(%r15), %r12", f"movq{A}%r12, -64(%rbp)", f"movq{A}-64(%rbp), %rax", f"movq{A}(%rax), %rsi"]
    assert chain(arith, lifted) == "mov (A) ; add $64,n0 ; T (n1)"
    assert len(C.analyse(spill, lifted)["lines"]) == 4


def test_overwritten_attacker_register_ends_the_chain(lifted):
    with pytest.raises(C.ChainError):
        chain([f"movq{A}$0, %r15", *CHASE], lifted)


def test_bare_prefix_line_is_refused(lifted):
    with pytest.raises(C.ChainError, match="prefix"):
        chain(["lock", f"addq{A}$1, (%rax)", *CHASE], lifted)


def test_family_is_complete_and_edits_are_minimal(fam):
    assert set(fam["variants"]) == set(CF.PREDICTED) and not fam["left_out"]
    for k, v in fam["variants"].items():
        b = v["body"]
        if v["edit"]["op"] == "replace":
            assert sum(x != y for x, y in zip(CHASE, b)) == 1 and len(b) == len(CHASE)
        else:
            i = v["edit"]["line"]
            assert b[:i] + b[i + 1:] == CHASE


def test_contrast_sides_have_the_same_opcodes_and_differ(fam):
    body = {"parent": CHASE, **{k: v["body"] for k, v in fam["variants"].items()}}
    assert len(fam["contrasts"]) == len(CF.CONTRASTS)
    for a, b in fam["contrasts"]:
        assert CF.opcodes(body[a]) == CF.opcodes(body[b]) and len(body[a]) == len(body[b]) and body[a] != body[b]


def test_fence_positions(fam):
    at = {k: fam["variants"][k]["body"].index("lfence") for k in ("fence_pre", "fence_mid", "fence_post")}
    assert at == {"fence_pre": 0, "fence_mid": 3, "fence_post": 4}


def test_check_rejects_a_wrong_side(lifted, fam):
    code = lambda b: C.build_many([(b, "r15")])[0]  # noqa: E731
    assert CF.check(code(CHASE), lifted, True)[0] == ""
    assert "touches a probe line" in CF.check(code(CHASE), lifted, False)[0]
    unlisted = {**lifted, "alphabet": [{"value": v, "line_addr": 0x7FF000 + 64 * i} for i, v in enumerate((0x6A0000, 0x7A4000))]}
    assert "still depends on the plant" in CF.check(code(CHASE), unlisted, False)[0]
    assert "own probe line" in CF.check(code(fam["variants"]["cut_transmit"]["body"]), lifted, True)[0]
    assert "own probe line" in CF.check(code(fam["variants"]["mask_ok"]["body"]), lifted, True)[0]


@pytest.mark.parametrize("x", PL.XS)
def test_mask_constants(x):
    arr = PL.T.ARR
    assert (arr + x) & CF.MASK_OK == arr and (arr + x) & CF.MASK_WIDE == arr + x
    assert all((arr + i) & CF.MASK_OK == arr + i for i in range(16))


def test_family_is_deterministic(lifted, fam):
    assert CF.family({"id": "t", "gated_body": CHASE, "lift": lifted}) == fam


# ---- scorer: verdicts decide labels, predictions never do
def _score(verdicts, monkeypatch, gate=(True, True)):
    from oracle.harness.pointer import score_counterfactual as S
    base = {"body": "leak", "twin": "safe", "null_empty": "safe", "null_nop": "safe"}
    v = {**base, **verdicts}
    jobs = [{"id": k, "role": None, "family": "f", "variant": k} for k in v]
    monkeypatch.setattr(S.R, "score", lambda j, r, V: {k: k for k in v})
    monkeypatch.setattr(S.R, "sample", lambda tv, *a: (v[tv], ""))
    monkeypatch.setattr(S, "load_gate", lambda *a: gate)
    return S.score(jobs, [], None)["families"][0]


def test_score_labels_follow_hardware_not_prediction(monkeypatch):
    f = _score({"cut_transmit": "leak", "fence_post": "leak", "fence_pre": "safe", "mask_ok": "abstain"}, monkeypatch)
    assert f["labels"] == {"cut_transmit": "leak", "fence_post": "leak", "fence_pre": "safe"}
    assert f["contrasts"] == [["fence_post", "fence_pre"]]


@pytest.mark.parametrize("bad", [{"body": "safe"}, {"twin": "leak"}, {"null_nop": "abstain"}])
def test_score_family_needs_its_controls(monkeypatch, bad):
    f = _score({**bad, "fence_post": "leak", "fence_pre": "safe"}, monkeypatch)
    assert not f["counts"] and not f["labels"] and not f["contrasts"]


def test_score_needs_the_gate(monkeypatch):
    assert not _score({"fence_pre": "safe"}, monkeypatch, gate=(True, False))["counts"]


def test_pilot_file_contrasts_are_opcode_equal():
    p = Path("oracle/build/counterfactual_v1/pilot.jsonl")
    if not p.exists():
        pytest.skip("pilot not built")
    fams = [json.loads(l) for l in open(p)]
    assert len({f["chain"]["chain"] for f in fams}) == len(fams)
    for f in fams:
        body = {"parent": f["parent"], **{k: v["body"] for k, v in f["variants"].items()}}
        for a, b in f["contrasts"]:
            assert CF.opcodes(body[a]) == CF.opcodes(body[b])


def test_gate_fences_stay_outside_the_window():
    from gen.counterfactual import GATE_FENCES, gate_fence
    asm = "gadget:\n\tmovq\t%rsp, %r14\n\tcmpq\tsz(%rip), %rdi\n\tjae\t.Lgate_arch\n\tnop\n.Lgate_arch:\n\tcmpq\tsz(%rip), %rdi\n"
    for k in GATE_FENCES:
        ls = [l.strip() for l in gate_fence(asm, k).splitlines()]
        assert ls.count("lfence") == 1
        i, bound = ls.index("lfence"), ls.index("cmpq\tsz(%rip), %rdi")
        assert {"fence_entry": i == 1, "fence_load": i + 1 == bound, "fence_else": ls[i - 1] == ".Lgate_arch:"}[k]
