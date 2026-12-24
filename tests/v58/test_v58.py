"""v58: text form, gate rules, and splitting."""
from v58 import gate, text
from v58.build import split, twins_of


def test_normalise_keeps_targets_and_hides_the_source():
    a = ["\tcmpq\tsz(%rip), %rdi", "\tjae\t.Lgate_arch", "\tmovq\t(%r15), %rax", ".Lgate_arch:", "unused:", "\tret"]
    b = ["cmp rdi, qword ptr [rip + other]", "jae .bb_1", "mov rax, qword ptr [r15]", ".bb_1:", "ret"]
    x, y = text.normalise([a])[0], text.normalise([b], intel=True)[0]
    assert x == y == ["\tcmpq\tsym0(%rip), %rdi", "\tjae\t.L0", "\tmovq\t(%r15), %rax", ".L0:", "\tretq"]
    assert not text.unresolved(x)
    assert text.unresolved([l for l in x if l != ".L0:"]) == ["\tjae\t.L0"]


def test_normalise_is_stable_and_isolates_a_bad_row():
    good = ["\tjne\t.L7", ".L7:", "\tcallq\tfree@PLT"]
    out = text.normalise([good, ["\tnot_an_instruction"], good])
    assert out[1] is None and out[0] == out[2] == text.normalise([out[0]])[0]


def row(label, body, cluster="c", stratum="template", **k):
    return {"label": label, "text": body, "cluster": cluster, "stratum": stratum, **k}


def test_rules_find_a_fence_shortcut_and_a_position_shortcut():
    n = ["\tnop"] * 9
    fence = [row("SAFE", n + ["\tlfence"]) for _ in range(20)] + [row("LEAK", n + ["\tnop"]) for _ in range(20)]
    r = gate.rules(fence, fence)
    assert r["fence present"] == 1.0 and r["best opcode (lfence)"] == 1.0 and r["length"] == 0.5
    late = [row("LEAK", n + ["\tlfence"]) for _ in range(20)] + [row("SAFE", ["\tlfence"] + n) for _ in range(20)]
    r = gate.rules(late, late)
    assert r["fence present"] == 0.5 and r["last fence position"] == 1.0


def test_split_keeps_clusters_whole_and_frozen_programs_in_test():
    rows = [row("LEAK", ["\tnop"], f"t{i % 10}", core=i % 10 < 5) for i in range(40)]
    rows += [row("SAFE", [f"\t{op}\t%rax"] * 9, op, "revizor", frozen=op == "incq") for op in ("incq", "decq", "negq") for _ in range(3)]
    split(rows)
    side = {}
    for r in rows:
        assert side.setdefault((r["stratum"], r["cluster"]), r["split"]) == r["split"]
    assert side["revizor", "incq"] == "test" and side["revizor", "decq"] == side["revizor", "negq"] == "train"
    core = {side["template", f"t{i}"] for i in range(5)}
    assert core == {"train", "test"}


def test_twins_use_the_body_when_there_is_one():
    a = [{"text": ["\tnop"] * 10, "bag": ["\tincq\t%rax"]}]
    assert not twins_of(a, [{"text": ["\tnop"] * 10, "bag": ["\tdecq\t%rax"]}])
    assert twins_of(a, [{"text": ["\tdecq\t%rax"], "bag": ["\tincq\t%rbx"]}]) == a


def test_prefixes_stay_with_their_instruction():
    t = text.normalise([["lock add qword ptr [r14 + rcx], 1", "rep stosb"]], intel=True)[0]
    assert t[0] == "\tlock addq\t$1, (%r14,%rcx)" and gate.ops({"text": t})[0] == "addq"
    assert text.normalise([t])[0] == t
