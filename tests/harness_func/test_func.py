"""Whole-function corpus, census and lift (oracle/harness/func)."""
import shutil

import pytest

pytest.importorskip("unicorn")
pytest.importorskip("capstone")
from oracle.archleak import tainted as T
from oracle.harness.func import census as S
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L

pytestmark = pytest.mark.skipif(not shutil.which(f"{T.LLVM}/llvm-mc"), reason="needs llvm-mc")

V1 = """	cmpl	4(%rdi), %esi
	jae	.L1
	movl	%esi, %esi
	movq	8(%rdi), %rax
	movq	(%rax,%rsi,8), %rax
	movl	(%rax), %eax
.L1:
	ret"""
O0 = """	pushq	%rbp
	movq	%rsp, %rbp
	movl	%edi, -4(%rbp)
	cmpl	$9, -4(%rbp)
	ja	.L1
	movl	-4(%rbp), %eax
	movzbl	tab(%rax), %eax
	movzbl	tab2(,%rax,8), %eax
.L1:
	popq	%rbp
	ret"""
MASKED = V1.replace("cmpl	4(%rdi), %esi", "cmpl	$7, %esi").replace("jae", "ja").replace("	movl	%esi, %esi\n", "	movl	%esi, %esi\n	andl	$7, %esi\n")
NO_BOUND = V1.replace("cmpl	4(%rdi), %esi", "testq	%rsi, %rsi").replace("jae", "je")
NO_TRANSMIT = V1.replace("	movl	(%rax), %eax\n", "")


def code(text):
    v, _ = C.victim(text.splitlines(), "f")
    assert v, _
    return C.assemble([v])[0][0]


def lifted(text):
    c = code(text)
    ch, st = S.chains(c)
    return ch, L.lift(c, ch, st["pointers"]) if ch else None


@pytest.mark.parametrize("text,bound", [(V1, "memory"), (O0, "constant")])
def test_textbook_function_is_found_and_lifted(text, bound):
    ch, r = lifted(text)
    assert [(c["access_kind"], c["bound_from"]) for c in ch] == [("index", bound)]
    assert r["status"] == "wrappable" and r["worlds"][0]["K"] >= L.MIN_K


@pytest.mark.parametrize("text", [NO_BOUND, NO_TRANSMIT])
def test_missing_link_is_no_candidate(text):
    assert lifted(text)[0] == []


def test_masked_index_abstains():
    """The mask leaves the access in bounds: a candidate by data flow, but no attack input exists."""
    ch, r = lifted(MASKED)
    assert ch and r["status"] == "abstain"
    assert r["search"]["secret cell is in bounds for another X"] > 0


def test_edits_are_recorded_and_literals_pinned():
    v, edits = C.victim(["	leaq	.LC0(%rip), %rdi", "	movl	$.LC1, %esi", "	cmpl	(%rdx), %eax", "	jne	other",
                         "	call	puts@PLT", "	movl	(%rdi), %eax", "	jmp	__x86_return_thunk"], "f")
    assert edits == ["jne	other", "call	puts@PLT", "jmp	__x86_return_thunk"]
    assert C.assemble([v])[0] is not None


def test_optimisation_level_is_the_last_flag():
    m = C._PRODUCER.search('	.string	"GNU C17 14.2.0 -g -O2 -O0 -O2 -fPIC"\n')
    import re
    assert re.findall(r"(?<!\S)-O\w*", m.group(1))[-1] == "-O2"
