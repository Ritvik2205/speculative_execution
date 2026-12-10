"""Row -> source program mapping for the assumed and unsourced rows audit."""
from oracle.audit.unsourced import family, kocher_sample_id, program


def test_kocher_clang_maps_to_round1_sample_id():
    assert kocher_sample_id("target/clang/07/any.o2.s") == "kocher/clang/07/any.o2"


def test_other_compilers_are_not_round1_samples():
    assert kocher_sample_id("target/intel/07/any.o2.s") is None
    assert kocher_sample_id("hwsw-contracts/target/p1/vanilla.s") is None


def test_program_is_relative_to_upstream_repo():
    row = {"source_file": "/tmp/specexec_external/spectector-benchmarks/target/gcc/03/any.o0.s"}
    assert program(row) == "target/gcc/03/any.o0.s"


def test_family():
    assert family({"src": "v54/data/benign_x86_64_gcc.jsonl"}) == "debian"
    assert family({"src": "v54/data/v54_train.jsonl", "external_source": "safeside"}) == "safeside"
    assert family({"src": "v54/data/v54_train.jsonl", "group": "base_spectre_1_x86"}) == "c_vulns"
    assert family({"src": "v54/data/v54_train.jsonl", "group": "phase7_x"}) == "phase7"


def test_window_functions_and_gadget(tmp_path):
    from oracle.audit.unsourced import in_gadget_function, window_functions
    p = tmp_path / "x.s"
    p.write_text("\t.text\n_helper:\n\tmovq %rax, %rbx\n\tretq\n_ZL8LeakBytem:\n"
                 "LBB0_1:\n\tcmpq %rdi, %rsi\n\tjae LBB0_2\n\tmovb (%rax), %al\nLBB0_2:\n\tretq\n")
    assert window_functions(["cmpq %rdi, %rsi", "jae .L1", "movb (%rax), %al"], p) == ["_ZL8LeakBytem"]
    assert window_functions(["movq %rax, %rbx", "ret", "cmpq %rdi, %rsi"], p) == ["_ZL8LeakBytem", "_helper"]
    assert window_functions(["nop"], p) is None
    assert in_gadget_function("safeside", ["_helper"], p) is False
    assert in_gadget_function("safeside", ["_ZL8LeakBytem"], p) is True


def test_safeside_main_with_inlined_gadget_is_undetermined(tmp_path):
    from oracle.audit.unsourced import in_gadget_function
    p = tmp_path / "x.s"
    p.write_text("_main:\n\tretq\n")
    assert in_gadget_function("safeside", ["_main"], p) is None
