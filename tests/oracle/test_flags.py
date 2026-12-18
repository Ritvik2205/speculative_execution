"""hw-flags@1 (oracle/translate/flags.py): which readers are fixed, what abstains,
and Unicorn equivalence on a few forms."""
from pathlib import Path

import pytest

from oracle.translate import flags as F

FAULT = Path(__file__).resolve().parents[2] / "oracle/translate/flag_fault/probes"


def test_exact_readers_left_alone():
    t = "\tcmpq\t%rbx, %rax\n\tjb\t.L\n\tnop\n.L:\n\tnop\n"
    assert not F.rewrite(t).changed


@pytest.mark.parametrize("name", ["a_and_jne", "a_neg_js", "b_add_jb", "b_inc_jb", "b_not_jb", "c_const_js"])
def test_fault_probes_fixed(name):
    r = F.rewrite((FAULT / f"{name}.s").read_text())
    assert r.changed and not r.abstain and not r.residual


def test_initial_flags_abstain():
    r = F.rewrite((FAULT / "b_adc_jae_taken.s").read_text())
    assert any("initial flags" in a for a in r.abstain)


def test_tier_b_abstains():
    r = F.rewrite("\taddq\t%rbx, %rax\n\tcmovoq\t%rcx, %rdx\n")
    assert any("tier B" in a for a in r.abstain)


def test_closure_fixes_downstream_exact_reader():
    # the inserted code for `and; jne` clobbers flags, so the later exact `cmp`-free reader
    # of the same flags must be fixed too
    t = "\tandq\t%rsi, %rax\n\tjne\t.L\n\tnop\n.L:\n\tsete\t%cl\n"
    r = F.rewrite(t)
    assert not r.abstain and r.n_fix == 2


@pytest.mark.parametrize("text", [
    "\taddb\t%dl, 4096(%r14,%rbx)\n\tsetb\t0(%r14)\n\tsetl\t1(%r14)\n",
    "\tcmpq\t%rsi, %rdi\n\tadcw\t$-7, %ax\n\tsetb\t0(%r14)\n\tsete\t1(%r14)\n",
    "\tnegl\t%eax\n\tcmovgw\t%bx, %cx\n",
    "\tshrq\t$1, %rax\n\tsetl\t0(%r14)\n\tjp\t.Lp\n\tmovb\t$1, 1(%r14)\n.Lp:\n\tnop\n",
])
def test_unicorn_equivalent(text):
    from oracle.translate import rewrite_equiv as E
    rw = F.rewrite(text, markers=True)
    assert rw.changed and not rw.abstain
    ins = E.gen_inputs(300, 7)
    for x in ins:
        x.regs["rbx"] &= 0xFF8
    r = E.equivalent(text, rw.text, ins, original_marked=E._mark(text))
    assert r["n_mismatch"] == 0, r["first_mismatch"]
