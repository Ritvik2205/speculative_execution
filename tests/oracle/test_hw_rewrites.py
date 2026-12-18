"""Tests for hw-rewrites@1 (oracle/translate/rewrite.py, rewrite_equiv.py): the exact
rewrites of tier A0 + A1 for Spectector (prereg amendment 2026-12-18, PHT round 5)."""
import json
from pathlib import Path

import pytest

from oracle.translate import asm
from oracle.translate.rewrite import muasm_len, parse, rewrite

needs_llvm = pytest.mark.skipif(not asm.have_llvm(), reason="llvm-mc not found")
PROBES = Path(__file__).resolve().parents[2] / "oracle/translate/probes/hw_rewrites"


def test_lock_is_dropped_and_nothing_else():
    r = rewrite("\tlock\t\tadcb\t$-1, (%r14,%rdi)\n\tnop\n")
    assert r.ok and r.rules == {"A0.lock": 1}
    assert "lock" not in r.text and "adcb\t$-1, (%r14,%rdi)" in r.text


def test_program_without_blockers_is_unchanged():
    t = "\taddq\t%rax, %rbx\n\tjne\t.L1\n.L1:\n\tnop\n"
    r = rewrite(t)
    assert not r.changed and r.text == t


def test_bt_abstains_when_zf_is_read_after_it():
    # bt leaves ZF unchanged; the rewrite's compare would clobber it
    r = rewrite("\tcmpq\t%rax, %rbx\n\tbtq\t$3, %rdx\n\tsete\t%cl\n")
    assert not r.ok and "x86 flags Z" in r.abstain[0]


def test_bt_followed_by_a_carry_reader_is_rewritten():
    r = rewrite("\tbtq\t$3, %rdx\n\tsetb\t%cl\n")
    assert r.ok and r.rules == {"A1.bt": 1} and "cmpq\t$1, %r8" in r.text


def test_spectector_flag_reader_through_and_blocks_bswap():
    # x86: `and` writes every flag, so they are dead; Spectector's `and` writes no flag, so jg
    # would read what the bswap rewrite left in c1/c2
    r = rewrite("\tbswapq\t%rdx\n\tandq\t$7, %rcx\n\tjg\t.L\n.L:\n\tnop\n")
    assert not r.ok and "Spectector flag state" in r.abstain[0]


def test_scratch_register_in_program_abstains():
    r = rewrite("\tbtq\t$3, %r8\n")
    assert not r.ok and "scratch" in r.abstain[0]


def test_jnp_becomes_jp_over_jmp():
    r = rewrite("\tjnp\t.Lx\n\tnop\n.Lx:\n\tnop\n")
    assert r.ok and "\tjp\t.Ltr_jnp_0" in r.text and "\tjmp\t.Lx" in r.text


def test_sets_rewrite_writes_no_flags():
    r = rewrite("\tsets\t%dil\n\tjne\t.L\n.L:\n\tnop\n")
    assert r.ok and "cmovsq\t%r15, %rdi" in r.text


def test_muasm_length_model_examples():
    _, ins = parse("\tadcl\t%edx, (%r14,%rcx)\n\tsetne\t%cl\n\tjp\t.L\n\tsbbq\t%rax, %rbx\n\tbtq\t$1, %rax\n")
    assert [muasm_len(i) for i in ins if i] == [5, 3, 3, 7, 1]


def test_window_accounting_records_steps():
    r = rewrite("\tcmpq\t$0, %rbx\n\tjne\t.Le\n\tbswapq\t%rax\n\tandq\t$4032, %rax\n\tmovq\t(%r14,%rax), %rdx\n.Le:\n\tnop\n")
    assert r.ok and r.window["steps_added"] > 0 and r.window["max_after"] > r.window["max_before"]
    assert not r.window["abstain"]


def test_window_inflation_abstains():
    body = "\tcmpq\t$0, %rbx\n\tjne\t.Le\n" + "\tbswapq\t%rax\n\tandq\t$1, %rax\n" * 9 + ".Le:\n\tnop\n"
    r = rewrite(body)
    assert not r.ok and any("window inflation" in a for a in r.abstain)


def test_every_probe_has_an_expected_verdict_and_rewrites():
    exp = json.loads((PROBES / "expected.json").read_text())
    names = {p.stem for p in PROBES.glob("*.s")}
    assert names == {k for k in exp if not k.startswith("_")}
    for n in names:
        r = rewrite((PROBES / f"{n}.s").read_text())
        assert r.ok, (n, r.abstain)
        assert exp[n]["rewritten"] == ("leak" if n.endswith("_leak") else "safe")


@needs_llvm
@pytest.mark.parametrize("text,flags", [
    ("\tbtsq\t$212, %rdx\n", "C"),
    ("\tbtrl\t$31, 4096(%r14,%rbx)\n", "C"),
    ("\tbtcw\t%si, 4096(%r14,%rbx)\n", "C"),
    ("\tbtq\t%rsi, %rcx\n", "C"),
    ("\tbsfw\t%si, %dx\n", "Z"),
    ("\tbsrq\t4096(%r14,%rbx), %rdx\n", "Z"),
    ("\tbsfl\t%edx, %edx\n", "Z"),
    ("\tbswapl\t%esi\n", ""),
    ("\tsetns\t%sil\n", "CPAZSO"),
    ("\tcltd\n", ""),
    ("\tcbtw\n", "CPAZSO"),
    ("\tjnp\t.Lt\n\tmovq\t$1, %rax\n.Lt:\n\tnop\n", "CPAZSO"),
    ("\tlock\tsbbw\t%dx, 4096(%r14,%rbx)\n", "CPAZSO"),
])
def test_unicorn_equivalence_per_form(text, flags):
    from oracle.translate import rewrite_equiv as E
    form = "btcw reg,mem" if "%si, 4096" in text else text.split()[0]
    r = rewrite(text, markers=True)
    res = E.equivalent(text, r.text, E._unit_inputs(150, 7, form), flags=flags, seed=7,
                       original_marked=E._mark(text))
    assert res["n_mismatch"] == 0, res


@needs_llvm
def test_unicorn_catches_a_wrong_rewrite():
    from oracle.translate import rewrite_equiv as E
    text = "\tbtsq\t$5, %rdx\n"
    wrong = "__rw_0:\n\torq\t$16, %rdx\n\tcmpq\t$0, %rdx\n"        # bit 4, not 5
    res = E.equivalent(text, wrong, E.gen_inputs(50, 3), flags="C", original_marked=E._mark(text))
    assert res["n_mismatch"] > 0
