"""The independent search on small programs with a known answer."""
import pytest

from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import search as SE
from oracle.harness.func import search_controls as SC
from oracle.harness.func import stage_func as F


def run(asm, budget=3000):
    t = C.victim(asm.splitlines(), "f")[0] if isinstance(asm, str) else asm
    code = C.assemble([t])[0][0]
    return code, SE.Search(code, budget).explore()


TEXTBOOK = F.CTL.format(mask="")
AFTER_CALL = "\tpushq\t%rbx\n\tmovq\t%rdi, %rbx\n\tcall\tother\n" + TEXTBOOK.replace("%rdi", "%rbx").replace("\tret", "\tpopq\t%rbx\n\tret") \
    .replace("%rsi", "%rcx").replace("cmpq", "movq\t8(%rbx), %rcx\n\tcmpq")
TAG = """	movslq	%esi, %rsi
	shlq	$4, %rsi
	addq	(%rdi), %rsi
	cmpl	$5, 8(%rsi)
	jne	.L1
	movq	(%rsi), %rdx
	movq	16(%rdx), %rax
.L1:
	ret"""
POINTER = """	cmpl	$0, 8(%rdi)
	je	.L1
	movq	16(%rdi), %rax
	movq	(%rax), %rax
.L1:
	ret"""


@pytest.mark.parametrize("asm,jump", [(TEXTBOOK, "jae"), (AFTER_CALL, "jae"), (TAG, "jne")])
def test_finds_leaks_and_the_checker_agrees(asm, jump):
    code, r = run(asm)
    assert r["status"] == "witness" and r["worlds"][0]["flush"] and r["worlds"][0]["bound"] == jump
    assert all(CW.check(code, w) == "ok" for w in r["worlds"])


def test_no_witness_when_masked_fenced_or_only_a_pointer_is_chosen():
    assert run(F.CTL.format(mask="\tandl\t$15, %esi\n"))[1]["status"] == "none"
    for asm in (TEXTBOOK, TAG):
        assert run(SC.fence_all(C.victim(asm.splitlines(), "f")[0]))[1]["status"] == "none"
    assert run(POINTER)[1]["status"] == "none"         # any object behind a checked pointer: not a leak by item 2


def test_same_result_twice_and_within_budget():
    a, b = run(TAG, 1000)[1], run(TAG, 1000)[1]
    assert a == b and a["runs"] <= 1000
