#!/usr/bin/env python3
"""Whole-function lift: a concrete world in which a census candidate would leak (Mac, Unicorn).

For a function with a candidate chain (oracle/harness/func/census.py) search for argument and memory
values such that, with the function's own code untouched,

  training  the architectural run goes bound -> access -> transmit and returns without a fault;
  attack    the same world with only X changed: the architectural run is identical up to the bound,
            leaves the other way, returns, and never touches the cell the access would have read. No X in
            the sweep reads that cell without speculation (so a correct index mask abstains);
  plant     with the bound forced to its trained side, the access reads that cell (the secret) and the
            transmit's address moves with its value over at least MIN_K distinct lines.

Status "wrappable" means such a world was found. It is a statement about emulated architectural runs,
not a leak. "abstain" means none was found within the search budget, which is not evidence of safety.

Memory is decided on first read: a cell read by a site the census saw used as an address base holds a
pointer to a fresh object, any other cell a small integer. The choices are recorded, so the final world is a
plain list of register and memory values.

    python3 -m oracle.harness.func.lift --functions <functions.jsonl>... --census <census.jsonl>... --out <lift.jsonl>
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import random
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UcError
from unicorn import x86_const as U

from oracle.archleak import tainted as T
from oracle.harness.func import census as CE
from oracle.harness.func import corpus as C

VERSION = "func-lift@2"             # @1 (never staged) could call an in-bounds cell the secret
SEED, TRIES, LIMIT = 20261223, 300, 1500
SWEEP = 256                             # X values tried by the in-bounds check, plus the code's constants
WALKS = 10                              # training worlds per chain that get an attack search
OBJ, OBJ_STEP, OBJ_END = 0x310000, 0x2000, 0x3F0000     # objects pointers lead to (base = middle of a step)
ALPHA = range(0x620000, 0x7E0000, 0x2000)               # pointer alphabet, two pages apart
RSP = T.STACK - 0x1000
STACK_LO = RSP - 0x8000
LINE, MIN_K, MAX_K = 64, 4, 64
REG = {r: getattr(U, f"UC_X86_REG_{r.upper()}") for r in CE.ARGS}
RELOAD_MAX = 0x800000


class World:
    def __init__(self, code: bytes):
        self.uc = T._paged()
        self.ctx = self.uc.context_save()
        self.uc.mem_write(T.CODE, code)
        self.uc.mem_write(T.HALT, b"\xf4")
        self.dirty: list = []

    def run(self, regs, cells, fill=None, force=None):
        """(trace, fault). cells: {(addr, size): value}, written in order. fill(pc, addr, size) -> value
        decides unwritten world cells on first read. force = (bound pc, occurrence, target pc)."""
        uc = self.uc
        for a, n in self.dirty:
            uc.mem_write(a, bytes(n))
        self.dirty = []
        uc.context_restore(self.ctx)
        known = set()
        for (a, n), v in cells.items():
            uc.mem_write(a, (v & ((1 << 8 * n) - 1)).to_bytes(n, "little"))
            self.dirty.append((a, n))
            known.update(range(a, a + n))
        uc.mem_write(RSP, T.HALT.to_bytes(8, "little"))
        self.dirty.append((RSP, 8))
        uc.reg_write(U.UC_X86_REG_RSP, RSP)
        for r, v in regs.items():
            uc.reg_write(REG[r], v & (2**64 - 1))
        tr, seen, pc = [], [0], [0]

        def on_code(u, a, s, _):
            pc[0] = a - T.CODE
            tr.append(("pc", pc[0]))
            if force and pc[0] == force[0]:
                seen[0] += 1
                if seen[0] == force[1]:
                    u.reg_write(U.UC_X86_REG_RIP, T.CODE + force[2])

        def on_read(u, k, a, s, v, _):
            if fill and not STACK_LO <= a < T.STACK and a not in known and 0 <= a < T.PHYS_LOW:
                val = fill(pc[0], a, s)
                u.mem_write(a, (val & ((1 << 8 * s) - 1)).to_bytes(s, "little"))
                self.dirty.append((a, s))
                known.update(range(a, a + s))
            tr.append(("r", a, s))

        def on_write(u, k, a, s, v, _):
            known.update(range(a, a + s))
            if a + s <= T.PHYS_LOW:
                self.dirty.append((a, s))
            tr.append(("w", a, s))

        hs = [uc.hook_add(UC_HOOK_CODE, on_code), uc.hook_add(UC_HOOK_MEM_READ, on_read),
              uc.hook_add(UC_HOOK_MEM_WRITE, on_write)]
        fault = None
        try:
            uc.emu_start(T.CODE, T.HALT, count=LIMIT)
            if uc.reg_read(U.UC_X86_REG_RIP) != T.HALT:
                fault = "did not return"
        except UcError as e:
            fault = str(e)
        for h in hs:
            uc.hook_del(h)
        # the world must be mappable: nothing in page 0..64K or above 8 MB, no store into code
        if not fault and any(e[0] != "pc" and (e[1] < 0x10000 or e[1] + e[2] > T.PHYS_LOW or
                                               T.CODE <= e[1] < T.CODE + T.CODE_SIZE) for e in tr):
            fault = "address outside the world"
        return tr, fault


def _constants(insns):
    out = set()
    for i in insns.values():
        if i.mnemonic in ("cmp", "test", "sub", "and", "add"):
            out.update(o.imm for o in i.operands if o.type == CE.X.X86_OP_IMM and abs(o.imm) < 1 << 31)
    return sorted({c + d for c in out for d in (-1, 0, 1)})


def _occurrence(tr, pc, before):
    return sum(e == ("pc", pc) for e in tr[:before])


def _at(tr, pc, start):
    """Index of the first memory access made by the instruction at pc at or after start."""
    for i in range(start, len(tr)):
        if tr[i] == ("pc", pc):
            for j in range(i + 1, len(tr)):
                if tr[j][0] == "pc":
                    break
                if tr[j][0] == "r":
                    return j
    return None


def lift(code: bytes, chains: list[dict], pointers: list, tries: int = TRIES) -> dict:
    insns = {i.address: i for i in CE.MD.disasm(code, 0)}
    ptr = {tuple(p) for p in pointers}
    consts = _constants(insns)
    rng = random.Random(SEED)
    w = World(code)
    stats = collections.Counter()
    chains = sorted((c for c in chains if c["transmit"] == "load"), key=lambda c: c["steps"])
    small = [0, 1, 2, 3, 4, 5, 7, 8, 16, 32, 100]
    done, walks = {}, collections.Counter()
    for _ in range(tries):
        objs, site, cells = [0], {}, {}

        def obj():
            objs[0] += 1
            a = OBJ + OBJ_STEP * objs[0]
            return a if a < OBJ_END else OBJ

        def integer():
            return rng.choice(consts) if consts and rng.random() < 0.45 else rng.choice(small)

        def fill(pc, a, n):
            is_ptr = n == 8 and (("load", pc) in ptr) != (rng.random() < 0.05)
            v = 0 if is_ptr and rng.random() < 0.1 else obj() if is_ptr else integer()
            cells[a, n] = v
            site.setdefault(pc, []).append((a, n))
            return v

        regs = {r: obj() if (("arg", r) in ptr) != (rng.random() < 0.05) else integer() for r in CE.ARGS}
        tr, fault = w.run(regs, {}, fill)
        if fault:
            stats["training faults"] += 1
            continue
        stats["training returns"] += 1
        pcs = {e[1]: i for i, e in reversed(list(enumerate(tr))) if e[0] == "pc"}
        for c in chains:
            key = (c["bound_pc"], c["access_pc"])
            if key in done or walks[key] >= WALKS or not all(c[k] in pcs for k in ("bound_pc", "access_pc", "transmit_pc")):
                continue
            ia = _at(tr, c["access_pc"], pcs[c["bound_pc"]])
            it = ia and _at(tr, c["transmit_pc"], ia + 1)
            if not it:
                continue
            stats["training walks the chain"] += 1
            walks[key] += 1
            r = _attack(w, c, regs, cells, site, tr, ia, rng, consts, insns, stats)
            if r:
                done[key] = r
        if len(done) >= 3 or len(done) and _ >= tries // 3:
            break
    out = {"lift_version": VERSION, "search": dict(stats)}
    if not done:
        return {**out, "status": "abstain", "reason": "chain walked, no attack input" if stats["training walks the chain"]
                else "no world walks the chain"}
    return {**out, "status": "wrappable", "worlds": sorted(done.values(), key=lambda r: r["window_insns"])}


def _in_bounds(w, c, regs, cells, spot, span, consts) -> bool:
    """True if some X that passes the bound reads the cell without speculation: then it is no secret."""
    for x in dict.fromkeys(list(range(SWEEP)) + consts):
        r2, c2 = dict(regs), dict(cells)
        if spot[0] == "arg":
            r2[spot[1]] = x
        else:
            c2[spot[1]] = x
        tr, _ = w.run(r2, c2)
        if any(e[0] == "r" and e[1] in span or e[0] == "r" and e[1] + e[2] - 1 in span for e in tr):
            return True
    return False


def _attack(w, c, regs, cells, site, tr, ia, rng, consts, insns, stats):
    # last occurrence of the bound before the access is the one to mistrain
    ib = max(i for i in range(ia) if tr[i] == ("pc", c["bound_pc"]))
    nth = _occurrence(tr, c["bound_pc"], ib + 1)
    nxt = next(e[1] for e in tr[ib + 1:] if e[0] == "pc")
    for kind, where in c["x"]:
        spots = [("arg", where)] if kind == "arg" else [("cell", s) for s in site.get(where, ())[:2]]
        for spot in spots:
            for x in dict.fromkeys([17, 40, 272, 1040, 3000] + rng.sample(consts, min(6, len(consts))) + [-2, -17, -300]):
                r2, c2 = dict(regs), dict(cells)
                if spot[0] == "arg":
                    r2[spot[1]] = x
                else:
                    c2[spot[1]] = x
                extra: dict = {}

                def fill0(pc, a, n):          # cells only the attack's own path reads: public zeros
                    extra[a, n] = 0
                    return 0

                at, fault = w.run(r2, c2, fill0)
                if fault or at[ib:ib + 1] != [("pc", c["bound_pc"])] or [e for e in at[:ib] if e[0] == "pc"] != \
                        [e for e in tr[:ib] if e[0] == "pc"] or at[ib + 1:ib + 2] == [("pc", nxt)]:
                    continue
                stats["attack input stopped by the bound"] += 1
                c2.update(extra)
                force = (c["bound_pc"], nth, nxt)
                st, _ = w.run(r2, c2, None, force)
                ja = _at(st, c["access_pc"], ib)
                if ja is None:
                    continue
                sa, sn = st[ja][1], st[ja][2]
                span = set(range(sa, sa + sn))
                arch = {b for t in (at, tr) for e in t if e[0] != "pc" for b in range(e[1], e[1] + e[2])}
                if not 0x10000 <= sa < T.CODE or span & arch or STACK_LO <= sa < T.STACK:
                    stats["secret cell not usable"] += 1
                    continue
                if _in_bounds(w, c, regs, cells, spot, span, consts):
                    stats["secret cell is in bounds for another X"] += 1
                    continue
                lines: dict = {}
                noise = {e[1] // LINE for t in (at, tr) for e in t if e[0] != "pc"} | {sa // LINE}
                window = None
                small_v = list(range(256)) if sn == 1 else list(range(0, 4096, 8))
                cands = small_v if c["use"] == "index" else list(ALPHA) + small_v if sn == 8 else small_v
                for v in cands:
                    t2, _ = w.run(r2, {**c2, (sa, sn): v}, None, force)
                    jt = _at(t2, c["transmit_pc"], ja + 1)
                    if jt is None:
                        continue
                    a = t2[jt][1]
                    if 0x10000 <= a < RELOAD_MAX:
                        noise |= {e[1] // LINE for j, e in enumerate(t2) if e[0] != "pc" and j != jt
                                  and not (sn == 8 and j > jt)}
                        lines.setdefault(a // LINE, v)
                        window = window or sum(e[0] == "pc" for e in t2[ib + 1:jt])
                    if len(lines) >= 2 * MAX_K:
                        break
                    if len(lines) <= 1 and v in (small_v[150], ALPHA[8]):     # the transmit does not move
                        break
                free = [(l * LINE, v) for l, v in sorted(lines.items()) if l not in noise]
                pick, last = [], None
                for a, v in free:
                    if last is None or a - last >= 2 * LINE:
                        pick.append({"line_addr": a, "value": v})
                        last = a
                if len(pick) < MIN_K:
                    stats["alphabet too small"] += 1
                    continue
                p1, p2 = pick[0]["value"], pick[-1]["value"]
                if w.run(r2, {**c2, (sa, sn): p1})[0] != w.run(r2, {**c2, (sa, sn): p2})[0]:
                    stats["broken: architectural run reads the secret"] += 1
                    continue
                return {**{k: c[k] for k in ("bound_pc", "bound", "access_pc", "transmit_pc", "use", "bound_from", "x_from")},
                        "x_at": list(spot) if spot[0] == "arg" else ["cell", *spot[1]],
                        "x_train": regs[spot[1]] if spot[0] == "arg" else cells[spot[1]], "x_attack": x,
                        "regs": regs, "cells": [[a, n, v] for (a, n), v in {**extra, **cells}.items()],
                        "secret_addr": sa, "secret_size": sn, "alphabet": pick[:MAX_K], "K": len(pick[:MAX_K]),
                        "trained_target": nxt, "bound_occurrence": nth, "window_insns": window}
    return None


def _job(batch):
    out = []
    for (r, cen), c in zip(batch, C.assemble([r["text"] for r, _ in batch])):
        base = {k: r[k] for k in ("id", "package", "file", "function", "opt", "text_sha1")}
        base.update({k: r[k] for k in ("side", "commit") if k in r}, calls=r.get("calls", 0))
        try:
            out.append({**base, **lift(c[0], cen["chains"], cen["pointers"])})
        except Exception as e:
            out.append({**base, "status": "error", "reason": f"{type(e).__name__}: {e}"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", nargs="+", required=True)
    ap.add_argument("--census", nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--resume", action="store_true", help="keep finished rows of --out and add the rest")
    a = ap.parse_args(argv)
    cen = {}
    for f in a.census:
        for r in map(json.loads, open(f)):
            if any(c["transmit"] == "load" for c in r.get("chains", ())):
                cen[r["id"]] = r
    rows = [(r, cen[r["id"]]) for f in a.functions for r in map(json.loads, open(f)) if r["id"] in cen]
    st = collections.Counter()
    if a.resume and a.out.exists():
        done = {json.loads(l)["id"] for l in open(a.out)}
        rows = [r for r in rows if r[0]["id"] not in done]
    with open(a.out, "a" if a.resume else "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
        for fu in cf.as_completed([ex.submit(_job, [r]) for r in rows]):
            out = fu.result()
            for o in out:
                f.write(json.dumps(o) + "\n")
                f.flush()
                st[o["status"], o.get("reason", "")[:70]] += 1
    print(*(f"{v:5d}  {k}" for k, v in st.most_common()), sep="\n")


if __name__ == "__main__":
    main()
