"""Chain cuts of whole functions: edits on the textbook control, and the label rules."""
import random

from oracle.harness.func import corpus as C
from oracle.harness.func import score_cuts as SC
from oracle.harness.func import stage_cuts as K
from oracle.harness.func import stage_edits as E
from oracle.harness.func import stage_func as F
from v58.detect.analysis import open_chains


def textbook():
    src = F.CTL.format(mask="").replace("movl	(%rdi), %eax", "movl	(%rdi), %eax\n\tmovq	8(%rdi), %rcx\n\tmovq	(%rcx), %rdx")
    text, _ = C.victim(src.splitlines(), "t")
    code = C.assemble([text])[0][0]
    q, pub, xa = E.pcs_of(code), 0x318000, 40
    alphabet = [{"value": p, "line_addr": p} for p in list(F.L.ALPHA)[::4]]
    other = 0x316000
    w = {"regs": {**{r: 0 for r in F.S.ARGS}, "rdi": F.CTL_OBJ}, "x_at": ["arg", "rsi"], "x_train": 3, "x_attack": xa,
         "cells": [[F.CTL_OBJ, 4, 16], [F.CTL_OBJ + 8, 8, other], [F.CTL_OBJ + 64, 8, F.CTL_TAB]]
         + [[F.CTL_TAB + 8 * i, 8, pub + 64 * i] for i in range(16)],
         "secret_addr": F.CTL_TAB + 8 * xa, "secret_size": 8, "alphabet": alphabet, "K": len(alphabet),
         "bound_pc": q[4], "bound_occurrence": 1, "trained_target": q[5], "access_pc": q[6], "transmit_pc": q[7]}
    return text, code, w


def test_parent_has_a_chain():
    text, code, w = textbook()
    assert K.CW.check(code, w) == "ok" and open_chains(code) > 0


def test_cuts_break_the_chain_and_the_control_keeps_it():
    text, code, w = textbook()
    good, left = K.variants("t", text, code, w)
    assert {"cut_transmit", "cut_chain", "rewire_off"} <= set(good), left
    ops = lambda c: [i.mnemonic for i in K.S.MD.disasm(c, 0)]
    for kind, g in good.items():
        assert ops(g["code"]) == ops(code) and g["code"] != code
        assert (open_chains(g["code"]) == 0) == (kind in K.CUTS)


def test_candidates_edit_the_right_line_only():
    text, code, w = textbook()
    q, lines = E.pcs_of(code), F.insn_lines(text)
    ia, it = q.index(w["access_pc"]), q.index(w["transmit_pc"])
    c = K.candidates(text, lines, ia, it, random.Random(0))
    assert {k for k, _ in c["cut_access"]} == {ia} and {k for k, _ in c["cut_transmit"]} == {it}
    assert not {k for k, _ in c["rewire_off"]} & {ia, it}


def test_labels():
    assert SC.label("cut_access", "safe") == "safe" and SC.label("cut_access", "leak") == "leak"
    assert SC.label("rewire_off", "safe") == "no_leak_seen"
    assert SC.why_not({"body": "leak", "twin": "safe"}, True) == ""
    assert SC.why_not({"body": "safe", "twin": "safe"}, True) and SC.why_not({"body": "leak", "twin": "leak"}, True)
    assert SC.why_not({"body": "leak", "twin": "safe"}, False)


def test_chain_cuts_change_one_mention_inside_the_window():
    text, code, w = textbook()
    q, lines = E.pcs_of(code), F.insn_lines(text)
    ia, it = q.index(w["access_pc"]), q.index(w["transmit_pc"])
    window = list(range(ia - 1, it + 1))
    a = K.candidates(text, lines, ia, it, random.Random(0))
    b = K.candidates(text, lines, ia, it, random.Random(0), window)
    assert not a["cut_chain"] and {k: v for k, v in a.items() if k != "cut_chain"} == {k: v for k, v in b.items() if k != "cut_chain"}
    for k, new in b["cut_chain"]:
        old = text[lines[k]]
        assert k in window and sum(x != y for x, y in zip(K.re.findall(r"%\w+", old), K.re.findall(r"%\w+", new))) == 1
    assert len(K.mentions("\tmovq\t(%rax,%rcx,8), %rax", ["rax", "rcx", "rdx"])) == 6
