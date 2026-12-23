"""Staging and scoring of whole functions (front end func_v1)."""
import re
import shutil

import pytest

pytest.importorskip("unicorn")
from oracle.archleak import tainted as T
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.func import score_func as SF
from oracle.harness.func import stage_func as F
from oracle.harness.pointer import report as R

pytestmark = pytest.mark.skipif(not shutil.which(f"{T.LLVM}/llvm-mc"), reason="needs llvm-mc")

# bound and table pointer 4 bytes apart: they share a cache line unless the object moves
V1 = """	cmpl	4(%rdi), %esi
	jae	.L1
	movl	%esi, %esi
	movq	8(%rdi), %rax
	movq	(%rax,%rsi,8), %rax
	movl	(%rax), %eax
.L1:
	ret"""


@pytest.fixture(scope="module")
def staged():
    from oracle.harness.func import census as S
    text, _ = C.victim(V1.splitlines(), "f")
    code = C.assemble([text])[0][0]
    ch, st = S.chains(code)
    r = {"id": "t", **L.lift(code, ch, st["pointers"])}
    _, p = F.prepare((r, text, code))
    assert isinstance(p, dict), p
    p["twin"] = C.assemble([p["twin_text"]])[0][0]
    p["twin_world"] = F.check_twin((code, p["twin"], p["world"]))
    return p


def test_bound_line_is_separated(staged):
    w, (cell,) = staged["world"], staged["flush"]
    assert not staged["shared_line"] and w["moved"] % 8 == 0
    others = {a // 64 for a, n, _ in w["cells"] if (a, n) != cell} | {w["secret_addr"] // 64}
    assert cell[0] // 64 not in others and CW.check(staged["code"], w) == "ok"


def test_twin_is_the_function_plus_one_fence(staged):
    w2 = staged["twin_world"]
    assert isinstance(w2, dict)
    assert staged["twin"][w2["trained_target"]:][:3] == b"\x0f\xae\xe8"
    assert w2["bound_pc"] < w2["trained_target"] < w2["access_pc"]


def test_parameter_file_holds_the_world(staged):
    """Read the file back as the C driver does; that world must still pass the full check."""
    w = staged["world"]
    t = iter(F.params(w, staged["flush"]).split())
    nx = lambda: next(t)
    hx = lambda: int(nx(), 16)
    assert [nx(), nx(), nx()] == ["mode", "func", "regs"]
    regs = {r: hx() for r in ("rdi", "rsi", "rdx", "rcx", "r8", "r9")}
    assert nx() == "cells"
    cells = [[hx(), int(nx()), hx()] for _ in range(int(nx()))]
    assert nx() == "x"
    arg, xa, xn, xt, xk = int(nx()), hx(), int(nx()), hx(), hx()
    assert nx() == "secret"
    sa, sn = hx(), int(nx())
    assert nx() == "flush"
    assert [hx() for _ in range(int(nx()))] == [a for a, _ in staged["flush"]]
    assert nx() == "K"
    al = [{"value": hx(), "line_addr": hx()} for _ in range(int(nx()))]
    back = {**w, "regs": regs, "cells": cells, "secret_addr": sa, "secret_size": sn, "alphabet": al,
            "x_at": ["arg", list(regs)[arg]] if arg >= 0 else ["cell", xa, xn], "x_train": xt, "x_attack": xk}
    assert next(t, None) is None and CW.check(staged["code"], back) == "ok"


def test_state_carried_between_calls_is_rejected(staged):
    """A function that counts its calls in memory the driver does not rewrite."""
    text, _ = C.victim(("	addl	$1, 0x330000\n	movl	0x330000, %ecx\n	movl	0x340000(,%rcx,4), %ecx\n" + V1).splitlines(), "g")
    code = C.assemble([text])[0][0]
    assert "earlier call" in F.replay(L.World(code), staged["world"])


def _run(jid, phase, test, hit, rep):
    n = 32
    sec = [(7 * i + rep) % 16 for i in range(n)]
    best = sec if hit else [(s + 1 + i % 15) % 16 for i, s in enumerate(sec)]
    return {"id": jid, "phase": phase, "test": test, "rep": rep, "gadget": jid, "seed": rep, "calib_ok": 1, "pinned": 1,
            "mapped": 1, "speculation_off": "no_mistraining" if test == 1 else "none", "floor": 4, "bytes": n, "values": 16,
            "secret": sec, "best": best, "best_hits": [150] * n, "second_hits": [0] * n}


@pytest.mark.parametrize("body,twin,masked,want", [(1, 0, 0, "leak"), (0, 0, 0, "no_leak_seen"),
                                                   (1, 1, 0, "leak_but_twin_leak"), (1, 0, 1, "gate_failed")])
def test_scorer(body, twin, masked, want):
    ctl = {"role": "positive", "expected": "leak", "control_kind": "load", "transmit_kind": "load"}
    meta = dict(distinct="p:f", package="p", opt="-O2", bound_from="memory", x_in="arg", use="index", window_insns=4,
                shared_line=False, moved=0, calls=0, aliases=[], role=None, function_id="f", transmit_kind="load")
    jobs = [{"id": R.POSCTL["load"], **ctl}, {"id": "ctl_masked", **ctl, "role": "negative", "expected": "safe"},
            {"id": "b", "variant": "body", **meta}, {"id": "t", "variant": "twin", **meta}]
    runs = []
    for rep in range(10):
        for t in (2, 1):
            for ph in ("posctl_start", "controls", "posctl_end"):
                runs.append(_run(R.POSCTL["load"], ph, t, t == 2, rep))
            runs += [_run("ctl_masked", "controls", t, masked and t == 2, rep),
                     _run("b", "programs", t, body and t == 2, rep), _run("t", "programs", t, twin and t == 2, rep)]
    res = SF.score(jobs, runs, R.harness_verdicts())
    assert res["functions"][0]["result"] == want
    assert re.search("NOT met", SF.table(res))
