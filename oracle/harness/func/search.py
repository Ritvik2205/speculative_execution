#!/usr/bin/env python3
"""Search a whole function for speculative leaks without the census (Mac, Unicorn; prereg 2026-12-29, second, item 3).

The census (census.py) is a static path walk that stops at calls and looks at relational jumps only. This search
runs the code and shares nothing with it but the emulator, the assembler and the disassembler:

  worlds    argument and memory values are drawn at random, or by changing one value of an earlier world that
            reached a new jump direction. A value that turns out to be used as an address is made a pointer, found
            by trying: when a run leaves the world, the last values it read are replaced one at a time;
  pairs     a training run and an attack run that differ in one value X, a number and never a whole pointer. Where their paths part, whatever conditional
            jump it is, the attack run is forced the training way;
  leak      on that forced path, within WINDOW instructions and before any lfence, a cell is read that neither run
            touches on its own, at another address than in the training run (X steers it); changing the cell's
            value moves the address of a later load over at least lift.MIN_K lines. No X of the sweep may read the cell
            without speculation, and neither run may depend on it.

A witness has the fields of a lift world, plus `flush`: the cells other than X that can turn the jump. Without
such a cell the jump does not wait for memory. A witness is a statement about emulated runs; hardware decides.

    python3 -m oracle.harness.func.search --functions F.jsonl --out W.jsonl          # rows: id, text
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import random
import re
import time
from pathlib import Path

from oracle.archleak import tainted as T
from oracle.harness.func import census as S          # only the disassembler and the register names
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L

VERSION = "func-search@1"
SEED, BUDGET, WINDOW, KEEP = 20261229, 10000, 200, 3
SMALL = [0, 1, 2, 3, 4, 5, 7, 8, 16, 32, 100]
X_TRY = [17, 40, 272, 1040, 3000, -2, -17, -300, 0, 1]
MAX_SPOTS = 24
MAX_FAIL = 6                                          # tries per (jump, access) that lead nowhere
in_world = lambda a: 0x10000 <= a < T.PHYS_LOW and not T.CODE <= a < T.CODE + T.CODE_SIZE
in_stack = lambda a: L.STACK_LO <= a < T.STACK


class Done(Exception):
    pass


class Search:
    def __init__(self, code: bytes, budget: int = BUDGET):
        self.w, self.budget, self.runs = L.World(code), budget, 0
        self.insns = {i.address: i for i in S.MD.disasm(code, 0)}
        self.cond = {a for a, i in self.insns.items() if i.mnemonic[0] == "j" and i.mnemonic != "jmp"}
        self.fence = {a for a, i in self.insns.items() if i.mnemonic == "lfence"}
        self.consts = L._constants(self.insns)
        # link-time addresses the code names: "is this field that object?" needs them as values
        self.addrs = sorted({m.group(0) for i in self.insns.values() for m in [re.search(r"0x30[0-9a-f]{4}\b", i.op_str)] if m})
        self.addrs = [int(a, 16) for a in self.addrs]
        self.rng = random.Random(SEED)
        self.ptr: set = set()                         # ("arg", r) or ("load", pc) seen to hold an address
        self.stats = collections.Counter()
        self.found: dict = {}
        self.fails = collections.Counter()

    # -------------------------------------------------------------- worlds
    def run(self, regs, cells, fill=None, force=None):
        if self.runs >= self.budget:
            raise Done
        self.runs += 1
        return self.w.run(regs, cells, fill, force)

    def obj(self):
        self.n_obj += 1
        a = L.OBJ + L.OBJ_STEP * self.n_obj
        return a if a < L.OBJ_END else L.OBJ

    def integer(self):
        return self.rng.choice(self.consts) if self.consts and self.rng.random() < 0.45 else self.rng.choice(SMALL)

    def value(self, key, size):
        if size == 8 and self.addrs and self.rng.random() < 0.08:
            return self.rng.choice(self.addrs)
        if size == 8 and key in self.ptr:
            return 0 if self.rng.random() < 0.08 else self.obj()
        return self.integer()

    def complete(self, regs, cells):
        """Run and fill in what is read; make pointers of the values that need it. (regs, cells, site, trace) or None."""
        cells = dict(cells)
        for _ in range(14):
            site = {}

            def fill(pc, a, n):
                cells[a, n] = self.value(("load", pc), n)
                return cells[a, n]

            tr, fault = self.run(regs, cells, fill)
            pc = None
            for e in tr:
                if e[0] == "pc":
                    pc = e[1]
                elif e[0] == "r" and (e[1], e[2]) in cells:
                    site.setdefault((e[1], e[2]), pc)
            if not fault:
                return regs, {k: v for k, v in cells.items()}, site, tr
            bad = next((j for j, e in enumerate(tr) if e[0] != "pc" and not in_world(e[1])), None)
            if bad is None and "address" not in fault and tr and tr[-1][0] == "pc" and "return" not in fault:
                bad = len(tr)                         # the access itself faulted and left no trace entry
            if bad is None:
                return None
            head = tr[:bad]
            order = [("load", site[k], k) for k in dict.fromkeys((e[1], e[2]) for e in reversed(head) if e[0] == "r")
                     if k in site and k[1] == 8] + [("arg", r, None) for r in S.ARGS]
            for kind, where, k in order[:12]:
                if (cells[k] if k else regs[where]) >= C.SYM_BASE:
                    continue
                r2, c2 = dict(regs), dict(cells)
                if k:
                    c2[k] = self.obj()
                else:
                    r2[where] = self.obj()
                t2, _ = self.run(r2, c2)
                if len(t2) > bad and t2[:bad] == head and t2[bad][0] != "pc" and in_world(t2[bad][1]):
                    self.ptr.add((kind, where))
                    regs, cells = r2, c2
                    self.stats["pointers learned"] += 1
                    break
            else:
                return None
            for a in [a for a in cells if a not in site and a != k]:      # read only on the old path
                del cells[a]
        return None

    def fresh(self):
        self.n_obj = 0
        return {r: self.value(("arg", r), 8) for r in S.ARGS}, {}

    def mutated(self, corpus):
        regs, cells, site, _, self.n_obj = self.rng.choice(corpus)
        regs, cells = dict(regs), dict(cells)
        for _ in range(self.rng.choice((1, 1, 2, 3))):
            k = self.rng.choice([*S.ARGS, *cells])
            if self.rng.random() < 0.3:               # a value seen elsewhere in this world, for "is it equal?"
                v = self.rng.choice([*regs.values(), *cells.values()]) + self.rng.choice((0, 0, 0, 1, -1))
                if isinstance(k, str):
                    regs[k] = v
                else:
                    cells[k] = v
            elif isinstance(k, str):
                regs[k] = self.value(("arg", k), 8)
            else:
                cells[k] = self.value(("load", site.get(k)), k[1])
        return regs, cells

    # -------------------------------------------------------------- pairs
    def explore(self) -> dict:
        corpus, seen = [], set()
        try:
            while True:
                w = self.complete(*(self.mutated(corpus) if corpus and self.rng.random() < 0.6 else self.fresh()))
                if w is None:
                    self.stats["training faults"] += 1
                    continue
                self.stats["training returns"] += 1
                pcs = [e[1] for e in w[3] if e[0] == "pc"]
                new = {(a, b) for a, b in zip(pcs, pcs[1:]) if a in self.cond} - seen
                if new or self.rng.random() < 0.15:
                    seen |= new
                    corpus.append((*w, self.n_obj))
                    self.pairs(*w)
        except Done:
            pass
        self.stats["jump directions seen"] = len(seen)
        ws = sorted(self.found.values(), key=lambda r: (not r["flush"], r["window_insns"]))
        return {"search_version": VERSION, "runs": self.runs, "search": dict(self.stats), "jumps": len(self.cond),
                "status": "witness" if ws else "none", "worlds": ws[:KEEP]}

    def pairs(self, regs, cells, site, tr):
        spots = [("arg", r) for r in S.ARGS] + [("cell", k) for k in cells if k in site]
        self.rng.shuffle(spots)
        for spot in spots[:MAX_SPOTS]:
            old = regs[spot[1]] if spot[0] == "arg" else cells[spot[1]]
            key = ("arg", spot[1]) if spot[0] == "arg" else ("load", site[spot[1]])
            if key in self.ptr or old >= C.SYM_BASE:
                continue                              # X is a number, as in every lifted world; never a whole pointer
            xs = self.rng.sample(X_TRY, 5) + self.rng.sample(self.consts, min(4, len(self.consts)))
            for x in dict.fromkeys(xs):
                if x != old:
                    self.pair(regs, cells, site, tr, spot, x)

    def pair(self, regs, cells, site, tr, spot, x):
        r2, c2, extra = dict(regs), dict(cells), {}
        if spot[0] == "arg":
            r2[spot[1]] = x
        else:
            c2[spot[1]] = x

        def zero(pc, a, n):
            extra[a, n] = 0
            return 0

        at, fault = self.run(r2, c2, zero)
        if fault:
            return
        p, q = ([(i, e[1]) for i, e in enumerate(t) if e[0] == "pc"] for t in (tr, at))
        k = next((k for k, (a, b) in enumerate(zip(p, q)) if a[1] != b[1]), None)
        if not k or p[k - 1][1] not in self.cond:
            return
        bound, target, ib, ia = p[k - 1][1], p[k][1], p[k - 1][0], q[k - 1][0]
        self.stats["pairs that part"] += 1
        c2.update(extra)
        nth = sum(a == bound for _, a in p[:k])
        force = (bound, nth, target)
        st, _ = self.run(r2, c2, None, force)
        end = self.window(st, ia)
        arch = {b for t in (at, tr) for e in t if e[0] != "pc" for b in range(e[1], e[1] + e[2])}
        there = {}                                    # address of each access in the training run, by place and count
        for pc, n, e, _ in self.accesses(tr, ib, len(tr)):
            there[pc, n] = e[1]
        for pc, n, e, j in self.accesses(st, ia, end):
            if e[0] != "r" or not 0x10000 <= e[1] < T.CODE or in_stack(e[1]) or set(range(e[1], e[1] + e[2])) & arch:
                continue
            if self.found.get((bound, pc), {}).get("flush") or self.fails[bound, pc] >= MAX_FAIL:
                continue
            if there.get((pc, n)) in (None, e[1]):
                self.stats["fixed cell"] += 1         # X does not steer it: not a leak by item 2
                continue
            got = self.leak(regs, r2, c2, cells, extra, tr, at, spot, x, force, st, ia, j, pc, e)
            if got:
                self.found[bound, pc] = got
                self.fails[bound, pc] += not got["flush"]      # look for one whose jump waits for memory
                if sum(bool(f["flush"]) for f in self.found.values()) >= KEEP:
                    raise Done
            else:
                self.fails[bound, pc] += 1

    def window(self, tr, i0):
        n = 0
        for i in range(i0 + 1, len(tr)):
            if tr[i][0] == "pc":
                n += 1
                if n > WINDOW or tr[i][1] in self.fence:
                    return i
        return len(tr)

    @staticmethod
    def accesses(tr, i0, end):
        """(pc, how often that pc ran since i0, event, index) of every memory access."""
        c, pc = collections.Counter(), None
        for i in range(i0 + 1, end):
            if tr[i][0] == "pc":
                pc = tr[i][1]
                c[pc] += 1
            else:
                yield pc, c[pc], tr[i], i

    def leak(self, regs, r2, c2, cells, extra, tr, at, spot, x, force, st, ia, ja, apc, e):
        sa, sn = e[1], e[2]
        self.stats["steered reads tried"] += 1
        run = lambda v: self.run(r2, {**c2, (sa, sn): v}, None, force)[0]
        small = list(range(256)) if sn == 1 else list(range(0, 4096, 8))
        trained = {ev[1] for ev in tr if ev[0] == "pc"}
        kinds = ([("pointer", list(L.ALPHA) + small)] if sn == 8 else []) + [("index", small)]
        after = lambda t: [(pc, n, ev[1], j) for pc, n, ev, j in self.accesses(t, ja, self.window(t, ia)) if ev[0] == "r"]
        stores = lambda t: [(pc, n, ev[1]) for pc, n, ev, _ in self.accesses(t, ja, self.window(t, ia)) if ev[0] == "w"]
        for use, cands in kinds:
            u, v = (cands[1], cands[5]) if use == "pointer" else (small[len(small) // 3], small[len(small) // 2])
            t1, t2 = run(u), run(v)
            m1 = {(pc, n): a for pc, n, a, _ in after(t1)}
            move = next(((pc, n) for pc, n, a, _ in after(t2) if pc in trained and (pc, n) in m1 and m1[pc, n] != a), None)
            if move is None:
                if stores(t1) != stores(t2):
                    self.stats["only a store moves"] += 1
                continue
            span = set(range(sa, sa + sn))
            both = {**cells, **extra}
            if L._in_bounds(_Counted(self), None, regs, both, spot, span, self.consts):
                self.stats["secret cell is in bounds for another X"] += 1
                return None
            noise = {ev[1] // 64 for t in (at, tr) for ev in t if ev[0] != "pc"} | {sa // 64}
            lines, window = {}, None
            for v in cands:
                t = run(v)
                hit = next(((a, j) for pc, n, a, j in after(t) if (pc, n) == move), None)
                if hit and 0x10000 <= hit[0] < L.RELOAD_MAX:
                    noise |= {ev[1] // 64 for j, ev in enumerate(t) if ev[0] != "pc" and j != hit[1] and not (sn == 8 and j > hit[1])}
                    lines.setdefault(hit[0] // 64, v)
                    window = window or sum(ev[0] == "pc" for ev in t[ia + 1:hit[1]])
                if len(lines) >= 2 * L.MAX_K:
                    break
            pick, last = [], None
            for l, v in sorted(lines.items()):
                if l not in noise and (last is None or l - last >= 2):
                    pick.append({"line_addr": l * 64, "value": v})
                    last = l
            if len(pick) < L.MIN_K:
                self.stats["alphabet too small"] += 1
                continue
            p1, p2 = pick[0]["value"], pick[-1]["value"]
            if self.run(r2, {**c2, (sa, sn): p1})[0] != self.run(r2, {**c2, (sa, sn): p2})[0]:
                self.stats["a run depends on the cell without speculation"] += 1
                return None
            flush, sites = self.waits_for(r2, c2, at, ia, regs, cells, tr, spot, x)
            j = self.insns[force[0]].mnemonic
            return {"bound_pc": force[0], "bound": j, "access_pc": apc, "transmit_pc": move[0], "use": use,
                    "bound_from": "memory" if flush else "other", "x_at": list(spot) if spot[0] == "arg" else ["cell", *spot[1]],
                    "x_train": regs[spot[1]] if spot[0] == "arg" else cells[spot[1]], "x_attack": x, "regs": regs,
                    "cells": [[a, n, v] for (a, n), v in both.items()], "secret_addr": sa, "secret_size": sn,
                    "alphabet": pick[:L.MAX_K], "K": len(pick[:L.MAX_K]), "trained_target": force[2],
                    "bound_occurrence": force[1], "window_insns": window, "flush": flush, "flush_sites": sites}
        return None

    def waits_for(self, r2, c2, at, ia, regs, cells, tr, spot, x):
        """Cells other than X that turn the jump when they change, in the attack or the training run, and their readers."""
        where, pc = {}, None
        for e in at[:ia]:
            if e[0] == "pc":
                pc = e[1]
            elif e[0] == "r" and not in_stack(e[1]) and (e[1], e[2]) in c2:
                where[e[1], e[2]] = pc
        if spot[0] == "cell":
            where.pop(spot[1], None)
        m = sum(e[0] == "pc" for e in at[:ia + 1])
        path = lambda t: [e[1] for e in t if e[0] == "pc"]
        p = (path(at), path(tr))                      # the same up to the jump
        out = []
        for k in list(where)[-24:]:
            for v in dict.fromkeys([0, 1, (1 << 8 * k[1] - 1) - 1, -1, x, x + 1, c2[k] ^ 1]):
                if v == c2[k]:
                    continue
                q = [path(self.run(r2, {**c2, k: v})[0])]
                if q[0][:m] == p[0][:m] and k in cells:
                    q.append(path(self.run(regs, {**cells, k: v})[0]))
                if any(a[:m] == b[:m] and len(a) > m and a[m] != b[m] for a, b in zip(q, p)):
                    out.append(k)
                    break
        return [list(k) for k in out], sorted({where[k] for k in out})


class _Counted:
    """The machine as lift._in_bounds wants it, with its runs counted against the budget."""
    def __init__(self, s):
        self.run = s.run


def _job(row):
    c = C.assemble([row["text"]])[0]
    base = {k: v for k, v in row.items() if k != "text"}
    if c is None:
        return {**base, "status": "does not assemble"}
    t = time.time()
    try:
        return {**base, **Search(c[0], row.get("budget", BUDGET)).explore(), "seconds": round(time.time() - t, 2)}
    except Exception as e:                            # reported, never dropped
        return {**base, "status": f"error: {type(e).__name__}: {e}"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--budget", type=int, default=BUDGET)
    a = ap.parse_args(argv)
    rows = [{**json.loads(l), "budget": a.budget} for l in open(a.functions)]
    st = collections.Counter()
    with open(a.out, "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
        for r in ex.map(_job, rows, chunksize=1):
            f.write(json.dumps(r) + "\n")
            f.flush()
            st[r["status"].split(":")[0]] += 1
            st["memory-bound witness"] += any(w["flush"] for w in r.get("worlds", ()))
    print(dict(st))


if __name__ == "__main__":
    main()
