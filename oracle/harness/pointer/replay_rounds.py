#!/usr/bin/env python3
"""Emulate the hardware's test-2 call sequence with memory carried between calls.

The lift traces every input from a clean image. pointer.c does not: per round it rewrites only
the public fill, the planted window and sz (set_world), then calls the gadget 6*train_per times
(training inputs, every (train_per+1)-th call the attack input), and repeats for many rounds.
A body that stores through a pointer it read can therefore change what a later call reads.
This replays that sequence in the lift's emulator and reports the first call that faults or
does not return.

    python3 -m oracle.harness.pointer.replay_rounds <stage dir> <body ident> [...]
    python3 -m oracle.harness.pointer.replay_rounds --screen in.jsonl kept.jsonl [jobs]   # before staging
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

from unicorn.x86_const import UC_X86_REG_RIP

from oracle.archleak import tainted as T
from oracle.harness.pointer import lift as PL

TRAIN_PER = 5


def params(p: Path):
    w = p.read_text().split()
    mode, x, n = w[1], int(w[3]), int(w[7])
    train = [int(v) for v in w[8:8 + n]]
    k = int(w[9 + n])
    vals = [int(w[10 + n + 2 * i], 16) for i in range(k)]
    return mode, x, train, vals


def replay(code: bytes, mode: str, attack_x: int, train: list[int], vals: list[int],
           rounds: int = 40, mistrain: bool = True, seed: int = 0):
    rng = random.Random(seed)
    uc = T._paged()
    uc.mem_write(T.CODE, code)
    uc.mem_write(T.HALT, b"\xf4")
    # The emulator backs the top page of the address space (negative pointers); the i5 process cannot
    # map it, so an access there is a crash (counterfactual pilot, 5522/rewire_off: 20 of 20 crashed).
    high: list = []
    uc.hook_add(T.UC_HOOK_MEM_READ | T.UC_HOOK_MEM_WRITE,
                lambda u, k, a, n, v, _: high.append(a), begin=PL.HW_HIGH, end=2**64 - 1)
    for r in range(rounds):
        v = rng.choice(vals)
        uc.mem_write(PL.PUBLIC_LO, PL.public_fill(mode))           # set_world
        uc.mem_write(T.SECRET, PL.window(mode, v))
        uc.mem_write(T.SZ, (16).to_bytes(8, "little"))
        tx = train[r % len(train)]
        for j in range(6 * TRAIN_PER - 1, -1, -1):
            x = attack_x
            if mistrain:
                x = attack_x if j % (TRAIN_PER + 1) == 0 else tx
            rsp = T.STACK - 0x100
            uc.mem_write(rsp, T.HALT.to_bytes(8, "little"))
            uc.reg_write(T.UC_X86_REG_RSP, rsp)
            uc.reg_write(T.UC_X86_REG_RDI, x)
            try:
                uc.emu_start(T.CODE, T.HALT, count=10_000)
            except T.UcError as e:
                return {"ok": False, "round": r, "call": 6 * TRAIN_PER - 1 - j, "x": x, "why": str(e)}
            if high:
                return {"ok": False, "round": r, "call": 6 * TRAIN_PER - 1 - j, "x": x,
                        "why": f"access outside mappable memory ({high[0] % 2**64:#x})"}
            pc = uc.reg_read(UC_X86_REG_RIP)
            if pc != T.HALT:
                return {"ok": False, "round": r, "call": 6 * TRAIN_PER - 1 - j, "x": x,
                        "why": f"did not return (rip={pc:#x})"}
    return {"ok": True}


def run_one(stage: Path, ident: str, variant: str = "body", **kw):
    base = re.sub(r"[^A-Za-z0-9_.-]", "_", ident)                  # as stage_template names files
    d = stage / "programs" / f"pht_v1_{base}_{variant}"
    code, err = T.assemble((stage / "src" / f"{base}.{variant}.s").read_text())
    if code is None:
        return {"ok": None, "why": err}
    mode, x, train, vals = params(d / "params.txt")
    return replay(code, mode, x, train, vals, **kw)


def screen_row(r: dict, rounds: int = 20) -> dict:
    """Pre-stage screen for a wrappable gated-gen row: body and fenced twin must survive the
    hardware's call sequence (test 2 with training, test 1 attack input only)."""
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.harness.pointer.lift_revizor import compile_template
    L = r["lift"]
    vals = [a["value"] for a in L["alphabet"]]
    for variant, fenced in (("body", False), ("twin", True)):
        asm, err = compile_template(render_spec_gate_tainted(r["gated_body"], attacker_reg=r.get("attacker_reg", "r15"),
                                                             fenced=fenced))
        code, err = T.assemble(asm) if asm else (None, err)
        if code is None:
            return {"ok": False, "variant": variant, "why": f"build: {err}"}
        for test, mis in ((2, True), (1, False)):
            res = replay(code, L["mode"], L["x"], L["train_xs"], vals, rounds=rounds, mistrain=mis)
            if not res["ok"]:
                return {**res, "variant": variant, "test": test}
    return {"ok": True}


def _screen(r):
    return {**r, "replay_screen": screen_row(r)}


if __name__ == "__main__":
    if sys.argv[1] == "--screen":                     # --screen in.jsonl kept.jsonl [jobs]
        import concurrent.futures as cf
        rows = [json.loads(l) for l in open(sys.argv[2])]
        with cf.ProcessPoolExecutor(int(sys.argv[4]) if len(sys.argv) > 4 else 8) as ex:
            out = list(ex.map(_screen, rows, chunksize=4))
        kept = [r for r in out if r["replay_screen"]["ok"]]
        Path(sys.argv[3]).write_text("".join(json.dumps(r) + "\n" for r in kept))
        Path(sys.argv[3]).with_suffix(".dropped.jsonl").write_text(
            "".join(json.dumps(r) + "\n" for r in out if not r["replay_screen"]["ok"]))
        print(f"replay screen: {len(rows)} rows, kept {len(kept)}, dropped {len(rows) - len(kept)}")
    else:
        stage = Path(sys.argv[1])
        for ident in sys.argv[2:]:
            print(ident, json.dumps(run_one(stage, ident)))
