from oracle.harness.func.stage_edits import parents_per_compiler


def f(i, opt, distinct="d", result="leak"):
    return {"function": i, "opt": opt, "distinct": distinct, "result": result}


def test_both_compilers_where_both_leak_and_never_more_than_n():
    rows = [f(f"g{k}", f"gcc-O{k}") for k in range(4)] + [f("c0", "clang-O0"), f("no", "clang-O2", result="no_leak_seen")]
    got = parents_per_compiler(rows, 3, 1)
    assert len(got) == 3 and "c0" in got and "no" not in got
    assert got == parents_per_compiler(rows[::-1], 3, 1)


def test_one_compiler_and_few_builds():
    assert parents_per_compiler([f("a", "gcc-O2"), f("b", "gcc-O0", "e")], 3, 1) == ["a", "b"]
