"""Degenerate-branch selector and stripper (prereg amendment 2026-12-17 second, item 4)."""
import pytest

from oracle.audit.degenerate_branch import pre_fence, rendered_body, selector, strip, select_side


def T(s):
    return [l.strip() for l in s.strip().splitlines()]


# --------------------------------------------------------------------------- selector
def test_load_test_degenerate_jcc_qualifies():
    s = selector(T("""
        movq %r15, %rcx
        pushq %rbx
        movq -16(%r15), %r15
        testq %r15, %r15
        ja .Lgen_spec_end
        .Lgen_spec_end:
    """))
    assert s.qualifies and s.labels == [".Lgen_spec_end"] and s.oob_loads == 1


def test_compare_with_memory_operand_qualifies():
    s = selector(T("""
        cmpl $256, -8(%r15)
        jne .Lgen_spec_end
        .Lgen_spec_end:
        movq $0xff, (%rax)
    """))
    assert s.qualifies and s.labels == [".Lgen_spec_end"]


def test_value_used_as_address_excluded():
    s = selector(T("""
        movq -8(%r15), %r11
        cmpb $0, (%r11,%rax)
        jne .Lx
        .Lx:
    """))
    assert not s.qualifies and "address" in s.reason


def test_value_used_as_address_after_jcc_excluded():
    s = selector(T("""
        movl -24(%r15), %r8d
        testl %r8d, %r8d
        je .Lgen_spec_end
        .Lgen_spec_end:
        movq (%r8), %rax
    """))
    assert not s.qualifies and "address" in s.reason


def test_value_propagated_then_used_as_address_excluded():
    s = selector(T("""
        movl -24(%r15), %r8d
        testl %r8d, %r8d
        je .L1
        .L1:
        movq %r8, %rcx
        addq $64, %rcx
        movb (%rcx), %al
    """))
    assert not s.qualifies and "address" in s.reason


def test_value_stored_excluded():
    s = selector(T("""
        movq -16(%r15), %rcx
        cmpq $65535, %rcx
        je .L1
        .L1:
        movq %rcx, -8(%rsp)
    """))
    assert not s.qualifies and "stored" in s.reason


def test_push_of_value_excluded():
    s = selector(T("""
        movq -16(%r15), %rcx
        testq %rcx, %rcx
        je .L1
        .L1:
        pushq %rcx
    """))
    assert not s.qualifies and "stored" in s.reason


def test_register_overwritten_before_use_qualifies():
    s = selector(T("""
        movq %r15, %rbx
        movl -16(%r15), %ebx
        testl %ebx, %ebx
        je .L1
        .L1:
        movl $0, %ebx
        movq (%rbx), %rax
    """))
    assert s.qualifies


def test_partial_write_keeps_taint():
    s = selector(T("""
        movq -16(%r15), %rbx
        testq %rbx, %rbx
        je .L1
        .L1:
        movb $0, %bl
        movq (%rbx), %rax
    """))
    assert not s.qualifies and "address" in s.reason


def test_arithmetic_on_value_without_observation_qualifies():
    s = selector(T("""
        movl -64(%r15), %r9d
        testl %r9d, %r9d
        jne .L1
        .L1:
        orq %rbx, %r10
        orq %r13, %r9
        movl (%r12), %ecx
    """))
    assert s.qualifies


def test_non_degenerate_jcc_excluded():
    s = selector(T("""
        movq -16(%r15), %rcx
        testq %rcx, %rcx
        je .L2
        nop
        .L2:
    """))
    assert not s.qualifies and "control transfer" in s.reason


def test_other_flag_reader_excluded():
    s = selector(T("""
        movq -16(%r15), %rcx
        testq %rcx, %rcx
        sete %al
        je .L1
        .L1:
    """))
    assert not s.qualifies and "flags" in s.reason


def test_sbb_after_flags_excluded():
    s = selector(T("""
        cmpl $1, -8(%r15)
        je .L1
        .L1:
        sbbl $-1, %r10d
    """))
    assert not s.qualifies


def test_flags_cleared_then_sbb_ok():
    s = selector(T("""
        cmpl $1, -8(%r15)
        je .L1
        .L1:
        cmpl $1, %r12d
        sbbl $-1, %r10d
    """))
    assert s.qualifies


def test_jcc_on_clean_flags_does_not_count():
    s = selector(T("""
        movq -16(%r15), %rcx
        cmpl $1, %eax
        je .L1
        .L1:
    """))
    assert not s.qualifies and "degenerate jcc" in s.reason


def test_no_oob_load_excluded():
    s = selector(T("""
        testq %r15, %r15
        je .L1
        .L1:
    """))
    assert not s.qualifies


def test_pointer_derived_load_counts_as_oob():
    s = selector(T("""
        leaq 8(%r15), %rax
        movq (%rax), %rdx
        movq (%rdx), %rcx
    """))
    assert not s.qualifies and "address" in s.reason


def test_escaped_pointer_reload_is_pointer():
    s = selector(T("""
        movq %r15, -8(%rsp)
        movq -8(%rsp), %rax
        movq (%rax), %rdx
        testq %rdx, %rdx
        je .L1
        .L1:
        movq (%rdx), %rcx
    """))
    assert not s.qualifies and "address" in s.reason


def test_escaped_pointer_without_reuse_qualifies():
    s = selector(T("""
        movq -32(%r15), %rdi
        cmpl $1, %edi
        jne .Lgen_spec_end
        .Lgen_spec_end:
        movq %r15, 1(%rbp)
    """))
    assert s.qualifies


def test_segment_prefixed_operand_is_memory():
    s = selector(T("""
        movq %r15, %rbx
        movl -16(%r15), %ebx
        testl %ebx, %ebx
        je .L1
        .L1:
        movq %fs:40, %r12
        movq %r12, 8(%rsp)
    """))
    assert s.qualifies


def test_unknown_instruction_while_tainted_excluded():
    s = selector(T("""
        movq -16(%r15), %rax
        testq %rax, %rax
        je .L1
        .L1:
        cqto
    """))
    assert not s.qualifies and "unsure" in s.reason


def test_call_excluded():
    s = selector(T("""
        movq -16(%r15), %rax
        testq %rax, %rax
        je .L1
        .L1:
        call foo
    """))
    assert not s.qualifies


def test_rmw_through_pointer_excluded():
    s = selector(T("""
        orb $56, 1(%r15)
        movq -16(%r15), %rax
        testq %rax, %rax
        je .L1
        .L1:
    """))
    assert not s.qualifies and "stored" in s.reason


# --------------------------------------------------------------------------- pre-fence
def test_pre_fence_stops_at_fence_after_core():
    leak = ["movl $8, %ecx", "movq -16(%r15), %r15", "testq %r15, %r15", "ja .L1", ".L1:",
            "movq (%r15), %rax", "lfence", "movq (%r15), %rbx"]
    core = ["movq -16(%r15), %r15", "testq %r15, %r15", "ja .L1", ".L1:"]
    assert pre_fence(leak, core) == leak[:6]
    assert pre_fence(leak, ["nope"]) is None


# --------------------------------------------------------------------------- stripper
RENDERED = """/* spectector-conf: zero_world_v1 */
\t.text
gadget:
movq $0, %rax
cmpq sz(%rip), %rdi
jae .Lgate_arch
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
movq $0, %rdi
xorq %r14, %r14
movq\t%r15, %rcx
jg\t.Lc1_gen_spec_end
movq\t-16(%r15), %r15
testq\t%r15, %r15
ja\t.Lc1_gen_spec_end
.Lc1_gen_spec_end:
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq\t%r15, %rcx
jg\t.Lc0_gen_spec_end
movq\t-16(%r15), %r15
testq\t%r15, %r15
ja\t.Lc0_gen_spec_end
.Lc0_gen_spec_end:
lfence
.Lgate_end:
ret
"""


def test_strip_removes_only_the_jcc_before_the_label_in_both_copies():
    out = strip(RENDERED, [".Lgen_spec_end"])
    lines = out.split("\n")
    assert "ja\t.Lc1_gen_spec_end" not in lines and "ja\t.Lc0_gen_spec_end" not in lines
    assert ".Lc1_gen_spec_end:" in lines and ".Lc0_gen_spec_end:" in lines
    assert "jg\t.Lc1_gen_spec_end" in lines and "jg\t.Lc0_gen_spec_end" in lines   # other jumps stay
    assert len(lines) == len(RENDERED.split("\n")) - 2
    assert out.replace("\n", "") == "".join(
        l for l in RENDERED.split("\n") if l not in ("ja\t.Lc1_gen_spec_end", "ja\t.Lc0_gen_spec_end"))


def test_strip_refuses_when_jcc_not_before_label():
    bad = RENDERED.replace("ja\t.Lc0_gen_spec_end\n", "")
    with pytest.raises(ValueError):
        strip(bad, [".Lgen_spec_end"])


def test_rendered_body_and_select_side():
    body, att = rendered_body(RENDERED)
    assert att == "r15" and body[0] == "movq\t%r15, %rcx" and ".Lgen_spec_end:" in body
    # the leading `jg` to the label is not degenerate, so this victim is excluded
    leak = [l for l in body]
    core = ["movq\t-16(%r15), %r15", "testq\t%r15, %r15", "ja\t.Lgen_spec_end", ".Lgen_spec_end:"]
    assert not select_side(leak, core, RENDERED).qualifies
    ok = RENDERED.replace("jg\t.Lc1_gen_spec_end\n", "").replace("jg\t.Lc0_gen_spec_end\n", "")
    leak = [l for l in rendered_body(ok)[0]]
    s = select_side(leak, core, ok)
    assert s.qualifies and s.labels == [".Lgen_spec_end"]
