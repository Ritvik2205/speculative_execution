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
