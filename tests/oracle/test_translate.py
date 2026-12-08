"""Tests for the translation layer (oracle/translate): the Spectector rewrite
keeps machine code, and a Spectector run counts as SAFE only when it
provably completed."""
import json

import pytest

from oracle.translate import asm
from oracle.translate.gas import normalize
from oracle.translate.spectector_verdict import (ABSTAIN, LEAK, SAFE, UNRUNNABLE, judge, judge_unfinished,
                                                parse_stats)

needs_llvm = pytest.mark.skipif(not asm.have_llvm(), reason="llvm-mc/objcopy/objdump/nm not found")


# --------------------------------------------------------------------------
# gas.normalize: rewrites keep the bytes
# --------------------------------------------------------------------------

@needs_llvm
def test_jcc_dot_plus_2_becomes_a_label_on_the_next_instruction():
    src = "victim:\n\tcmpq %rsi, %rdi\n\tjne .+2\n\tmovq (%rdi), %rax\n\tret\n"
    r = normalize(src)
    assert ".+2" not in r.text and r.fidelity == "identical" and not r.losses
    lines = r.text.splitlines()
    jne = next(i for i, l in enumerate(lines) if "jne" in l)
    lab = lines[jne].split()[-1]
    assert lines[jne + 1] == lab + ":"


@needs_llvm
def test_self_relative_target_past_the_end_gets_an_end_label():
    src = "victim:\n\tje .+2\n"
    r = normalize(src)
    assert r.fidelity == "identical" and r.text.rstrip().endswith(":")


@needs_llvm
def test_self_relative_target_inside_an_instruction_is_a_loss():
    src = "victim:\n\tje .+3\n\tmovq (%rdi), %rax\n\tret\n"
    r = normalize(src)
    assert any("inside an instruction" in l for l in r.losses) and not r.lossless


@needs_llvm
def test_numeric_labels_are_renamed_forward_and_backward():
    src = "victim:\n1:\n\tdecq %rdi\n\tjne 1b\n\tje 1f\n\tnop\n1:\n\tret\n"
    r = normalize(src)
    assert r.fidelity == "identical" and "1b" not in r.text and "1f" not in r.text
    assert "jne\t.Ltr_num1_0" in r.text.replace(" ", "\t") or "jne .Ltr_num1_0" in r.text


@needs_llvm
def test_block_comments_are_removed():
    src = "victim: /* entry */\n\tmovq (%rdi), %rax /* load */\n\tret\n"
    r = normalize(src)
    assert "/*" not in r.text and r.fidelity == "identical"


@needs_llvm
@pytest.mark.parametrize("alias,canon", [("jz", "je"), ("jnz", "jne"), ("jc", "jb"),
                                         ("cmovz", "cmove"), ("setz", "sete"),
                                         ("setc", "setb"), ("jnae", "jb")])
def test_condition_code_aliases_keep_the_opcode(alias, canon):
    body = {"j": f"\t{alias} .Lx\n", "c": f"\t{alias} %rsi, %rax\n", "s": f"\t{alias} %al\n"}
    src = "victim:\n\tcmpq %rsi, %rdi\n" + body[alias[0]] + ".Lx:\n\tret\n"
    r = normalize(src)
    assert r.fidelity == "identical"
    assert f"\t{canon} " in r.text or f" {canon} " in r.text


@needs_llvm
def test_unmodelled_instructions_are_losses():
    src = "victim:\n\tclflush (%rdi)\n\tjo .Lx\n\tcall *8(%rax)\n\tmovb %ah, %al\n.Lx:\n\tret\n"
    losses = " ".join(normalize(src).losses)
    for w in ("clflush", "'jo'", "memory-indirect", "%ah"):
        assert w in losses


@needs_llvm
def test_endbr_is_a_loss_upstream_only():
    src = "victim:\n\tendbr64\n\tret\n"
    assert normalize(src).losses
    assert not normalize(src, target="combined").losses


@needs_llvm
def test_unassemblable_input_is_reported():
    r = normalize("victim:\n\txorl %rsi, %rsi\n\tret\n")
    assert r.fidelity == "unassemblable"


@needs_llvm
def test_intel_to_att_round_trip_is_byte_identical():
    src = ".Lb:\n  and rax, 0b111111000000\n  mov rbx, qword ptr [r14 + rax]\n  jne .Lb\n  lfence\n"
    att, err = asm.intel_to_att(src)
    assert att and not err
    assert asm.same_program(asm.assemble(src, "intel"), asm.assemble(att))


# --------------------------------------------------------------------------
# spectector_verdict.judge: SAFE only when the analysis completed
# --------------------------------------------------------------------------

def _path(status="safe", **kw):
    p = {"status": status, "unsupported_ins": 0, "unknown_labels": [], "indirect_jumps": [],
         "steps": 10, "trace_length": 4, "concolic_stats": []}
    p.update(kw)
    return p


def _stats(status, *paths):
    d = {"status": status, "paths": {"length": len(paths)}}
    for k, p in enumerate(paths):
        d["paths"][str(k)] = p
    return d


def test_clean_safe_is_safe():
    assert judge(_stats("safe", _path(), _path())).verdict == SAFE


def test_leak_is_leak():
    j = judge(_stats("data", _path(), _path("data", trace_length=8)))
    assert j.verdict == LEAK and j.trace_length == 8


def test_leak_on_a_path_with_unsupported_instructions_abstains():
    assert judge(_stats("data", _path("data", unsupported_ins=1))).verdict == ABSTAIN


@pytest.mark.parametrize("bad", [
    {"unknown_labels": ["ext_lfence"]},          # F-7 / B-2: halted at an external call
    {"indirect_jumps": [12]},                     # J-1: indirect jump ends the trace
    {"unsupported_ins": 2},                       # on any path, not only path 0
    {"status": "unknown_noninter"},               # Z-1: solver unknown
    {"status": "global_timeout"},
    {"concolic_stats": [{"len": 3, "time": 1, "status": "unknown"}]},
])
def test_unproven_safe_on_a_later_path_abstains(bad):
    s = _stats("safe", _path(), _path(**bad))
    assert judge(s).verdict == ABSTAIN


def test_indirect_jump_halts_upstream_only():
    s = _stats("safe", _path(indirect_jumps=[7]))
    assert judge(s).verdict == ABSTAIN
    assert judge(s, versions="1").verdict == SAFE


def test_step_budget_message_abstains():
    out = "WARNING: maximum number of steps reached -- ignoring remaining path"
    assert judge(_stats("safe", _path()), out).verdict == ABSTAIN


def test_v2_without_endbr_abstains_and_with_endbr_does_not():
    s = _stats("safe", _path(indirect_jumps=[3]))
    assert judge(s, versions="2", program_text="gadget:\n\tcall *%rax\n").verdict == ABSTAIN
    assert judge(s, versions="2", program_text="leaky:\n\tendbr64\n\tret\n").verdict == SAFE


def test_class_outside_the_model_abstains():
    assert judge(_stats("safe", _path()), vuln_class="SPECTRE_V4").verdict == ABSTAIN
    assert judge(_stats("safe", _path()), versions="4", vuln_class="SPECTRE_V4").verdict == SAFE
    assert judge(_stats("data", _path("data")), vuln_class="L1TF").verdict == ABSTAIN


def test_benign_and_broken_samples_are_judged_not_abstained():
    assert judge(_stats("safe", _path()), vuln_class="BENIGN").verdict == SAFE
    assert judge(_stats("data", _path("data")), vuln_class="BROKEN").verdict == LEAK


def test_missing_path_records_abstain():
    s = {"status": "safe", "paths": {"length": 2, "0": _path()}}
    assert judge(s).verdict == ABSTAIN


def test_no_stats_is_unrunnable():
    assert judge({}).verdict == UNRUNNABLE


def test_parse_stats_takes_the_last_object():
    t = json.dumps(_stats("data", _path("data"))) + "," + json.dumps(_stats("safe", _path())) + ","
    assert parse_stats(t)["status"] == "safe"


# Amendment 2026-12-08 (Spectector judge), rule J1: sfence/mfence are not barriers.
def test_safe_with_sfence_or_mfence_abstains():
    for fence in ("sfence", "mfence", "  SFENCE", "L1: mfence"):
        j = judge(_stats("safe", _path()), program_text=f"mov (%rdi), %rax\n{fence}\nret\n")
        assert j.verdict == ABSTAIN and any("J1" in r for r in j.reasons), fence
    assert judge(_stats("safe", _path()), program_text="mov (%rdi), %rax\nlfence\nret\n").verdict == SAFE


def test_leak_with_sfence_stays_leak():
    assert judge(_stats("data", _path("data")), program_text="sfence\n").verdict == LEAK


# Rule J2: a leak witness printed before the kill is a leak.
def test_killed_run_with_witness_is_leak():
    out = "  a=[pc=0,...]\ntrace:\n[Found data leak]\n"
    j = judge_unfinished(out, "137")
    assert j.verdict == LEAK and any("J2" in r for r in j.reasons)
    assert judge_unfinished("[Found control leak]", "137").verdict == LEAK


def test_killed_run_without_witness_is_unrunnable():
    assert judge_unfinished("still exploring\n", "137").verdict == UNRUNNABLE
    assert judge_unfinished("", "1").verdict == UNRUNNABLE


def test_killed_witness_outside_model_or_unsupported_abstains():
    assert judge_unfinished("[Found data leak]", "137", vuln_class="L1TF").verdict == ABSTAIN
    assert judge_unfinished("unsupported instruction bt\n[Found data leak]", "137").verdict == ABSTAIN


# Rule J3: a policy (conf) is passed only with its declared source.
def test_conf_without_source_is_refused():
    from oracle.translate.spectector_run import Sample, run_batch
    with pytest.raises(ValueError, match="J3"):
        run_batch([Sample("x", "ret\n", None, None, "c(...)")], batch="test_j3")


def test_apx_only_text_does_not_assemble():
    from oracle.translate.asm import assemble, have_llvm
    import pytest
    if not have_llvm():
        pytest.skip("needs llvm")
    assert not assemble("sall %r8d, %esi").ok          # APX new-data-destination shl
    assert not assemble("movq %r16, %rax").ok          # APX extended register (REX2)
    assert assemble("sall %cl, %esi").ok
    assert assemble("vpaddd %zmm1, %zmm2, %zmm3").ok   # EVEX, but AVX-512 (map 1), not APX
