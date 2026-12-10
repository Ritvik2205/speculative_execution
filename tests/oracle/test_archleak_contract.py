"""Broken check on whole victim(x)-contract programs (Kocher layout), synthetic programs only."""
import shutil

import pytest

pytestmark = pytest.mark.skipif(not shutil.which("/opt/homebrew/opt/llvm/bin/llvm-mc"), reason="needs llvm-mc")


def program(body: list[str], entry: str = "victim_function") -> str:
    """Kocher's shape: a helper before the entry, data defined in .data/.bss."""
    return "\n".join([
        "\t.text", "\t.globl\thelper", "helper:", "\tud2",
        "\t.globl\t" + entry, entry + ":",
        "\tmovl\tarray1_size(%rip), %eax", "\tcmpq\t%rdi, %rax", "\tjbe\t.LBB0_2",
        *body,
        ".LBB0_2:", "\tretq",
        "\t.data", "\t.globl\tarray1_size", "array1_size:", "\t.long\t16",
        "\t.section\t.bss,\"aw\",@nobits", "array2:", "\t.zero\t131072",
        "\t.comm\ttemp,1,1",
    ]) + "\n"


V1 = ["\tleaq\tarray1(%rip), %rcx", "\tmovzbl\t(%rcx,%rdi), %eax", "\tshlq\t$9, %rax",
      "\tleaq\tarray2(%rip), %rcx", "\tmovb\t(%rax,%rcx), %al", "\tandb\t%al, temp(%rip)"]


def test_text_only_drops_data_sections():
    from oracle.archleak.contract import text_only
    t = text_only(program(V1))
    assert "array1_size:" not in t and ".zero" not in t and ".comm" not in t and "victim_function:" in t


def test_bounds_checked_v1_is_not_broken():
    from oracle.archleak.contract import check_program
    r = check_program(program(V1), "victim_function")
    assert r["verdict"] == "not_broken" and r["faulting_inputs"] == 0, r


def test_entry_is_not_the_first_function():
    # helper (ud2) is at offset 0; starting there would fault on every input
    from oracle.archleak.contract import check_program
    assert check_program(program(V1), "victim_function")["faulting_inputs"] == 0


def test_unchecked_read_past_array1_is_broken():
    from oracle.archleak.contract import check_program
    body = ["\tleaq\tarray1(%rip), %rcx", "\tmovzbl\t16(%rcx,%rdi), %eax", "\tshlq\t$9, %rax",
            "\tleaq\tarray2(%rip), %rcx", "\tmovb\t(%rax,%rcx), %al"]
    r = check_program(program(body), "victim_function")
    assert r["verdict"] == "broken", r


def test_missing_entry_is_unrunnable():
    from oracle.archleak.contract import check_program
    assert check_program(program(V1), "nope")["verdict"] == "unrunnable"


def test_alias_keeps_longer_names():
    from oracle.archleak.contract import alias
    assert alias("array1_size(%rip) array1(%rip) array10 my_array1") == "sz(%rip) arr(%rip) array10 my_array1"


def test_alias_rewrites_att_immediates():
    # FastSpec's clang -O0 output takes the array address as an immediate: addq $array1, %rax
    from oracle.archleak.contract import alias
    assert alias("addq $array1, %rax") == "addq $arr, %rax"


def test_real_compiler_output_shape_runs():
    # .cfi directives (eh_frame relocations) and a call to a global helper defined in
    # the same file (PLT32 relocation) are both in real FastSpec/Kocher output.
    from oracle.archleak.contract import check_program
    body = ["\t.cfi_startproc", "\tcallq\thelper2", *V1, "\t.cfi_endproc"]
    src = program(body).replace("\t.data", "\t.text\n\t.globl\thelper2\nhelper2:\n\tretq\n\t.data", 1)
    r = check_program(src, "victim_function")
    assert r["verdict"] == "not_broken", r
