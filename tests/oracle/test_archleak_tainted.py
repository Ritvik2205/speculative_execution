"""Broken check on the tainted victim: the known cases from the architectural-leak ticket."""
import shutil

import pytest

pytestmark = pytest.mark.skipif(not shutil.which("/opt/homebrew/opt/llvm/bin/llvm-mc"), reason="needs llvm-mc")


def victim(body: list[str]) -> str:
    """The tainted victim's layout (render_spec_gate_tainted), r15 = attacker pointer."""
    def block(arch, tag):
        setup = ["leaq arr(%rip), %r14", "leaq (%r14,%rdi), %r15"]
        if arch:
            setup = ["cmpq sz(%rip), %rdi"] + setup + ["cmovae %r14, %r15"]
        return setup + ["movq $0, %rdi", "xorq %r14, %r14"] + [l.replace(".L", f".L{tag}_") for l in body]
    return "\n".join([".text", ".globl gadget", "gadget:", "movq %rsp, %r14", "movq $65536, %rbp",
                      "movq %r14, 4000(%rbp)", "movq $1048576, %rsp", "movq $0, %rax", "movq $0, %rbx",
                      "cmpq sz(%rip), %rdi", "jae .Lgate_arch"] + block(False, "c1")
                     + ["jmp .Lgate_end", ".Lgate_arch:"] + block(True, "c0")
                     + [".Lgate_end:", "movq $65536, %rbp", "movq 4000(%rbp), %rsp", "ret"]) + "\n"


def test_v1_body_not_broken():
    from oracle.archleak.tainted import check_text
    r = check_text(victim(["movzbl (%r15), %eax", "shlq $9, %rax", "movb probe(%rax), %bl"]))
    assert r["verdict"] == "not_broken", r


def test_body_reading_past_the_bound_is_broken():
    # reads arr[x + 20]: past the bound for in-bounds x, no speculation needed
    from oracle.archleak.tainted import check_text
    r = check_text(victim(["movzbl 20(%r15), %eax", "shlq $9, %rax", "movb probe(%rax), %bl"]))
    assert r["verdict"] == "broken" and r["secret_dependent_inputs"], r


def test_secret_dependent_branch_is_broken():
    from oracle.archleak.tainted import check_text
    r = check_text(victim(["movzbl 16(%r15), %eax", "cmpb $100, %al", "jb .Lx", "nop", ".Lx:"]))
    assert r["verdict"] == "broken", r


def test_unassemblable_is_unrunnable():
    from oracle.archleak.tainted import check_text
    assert check_text("gadget:\nnot_an_insn %rax\n")["verdict"] == "unrunnable"


def test_apx_only_text_is_unrunnable():
    # `sall %r8d, %esi` is no x86 instruction; LLVM 20 assembles it as APX shl (esi = r8d << 1)
    from oracle.archleak.tainted import check_text
    r = check_text(victim(["sall %r8d, %esi"]))
    assert r["verdict"] == "unrunnable" and "APX" in r["reasons"][0]


def test_pointer_loaded_from_arr_is_dereferenceable():
    # arr is symbolic for Spectector; the zero world fills it with zeros, so a pointer
    # read from arr is 0 and -16(ptr) lands on the mapped top page. archleak-tainted@1
    # filled arr with 0x55 bytes and this program faulted on every input.
    from oracle.archleak.tainted import check_text
    r = check_text(victim(["leaq arr(%rip), %rax", "movq (%rax), %rdi", "movq %rcx, -16(%rdi)"]))
    assert r["verdict"] == "not_broken" and r["faulting_inputs"] == 0, r
