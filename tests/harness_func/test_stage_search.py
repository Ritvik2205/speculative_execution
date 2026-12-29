"""Staging of search witnesses: the fenced version stops the forced path before it reads anything."""
import pytest

from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.func import search as SE
from oracle.harness.func import search_controls as SC
from oracle.harness.func import stage_func as F
from oracle.harness.func import stage_search as SS

TAKEN = """	movl	(%rdi), %eax
	cmpq	%rax, %rsi
	jb	.L2
	ret
.L2:
	movq	64(%rdi), %rax
	movq	(%rax,%rsi,8), %rax
	movq	(%rax), %rax
	ret"""


@pytest.mark.parametrize("asm", [F.CTL.format(mask=""), TAKEN])
def test_fenced_version_reads_nothing_on_the_forced_path(asm):
    t = C.victim(asm.splitlines(), "f")[0]
    code, code2 = (c[0] for c in C.assemble([t, SC.fence_all(t)]))
    ws = SE.Search(code, 3000).explore()["worlds"]
    rows = [p for _, p in SS.prepare((t, code, code2, ws))]
    assert rows and any(not isinstance(p, str) for p in rows)
    for p in rows:
        if isinstance(p, str):
            continue
        w = p["world2"]
        assert p["flush"]
        tr, _ = L.World(code2).run(*F._inputs(w, w["x_attack"]), None, (w["bound_pc"], w["bound_occurrence"], w["trained_target"]))
        i = max(k for k, e in enumerate(tr) if e == ("pc", w["bound_pc"]))
        assert tr[i + 1] == ("pc", w["trained_target"]) and code2[w["trained_target"]:][:3] == b"\x0f\xae\xe8"
