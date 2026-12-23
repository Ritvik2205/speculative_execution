#!/usr/bin/env python3
"""Re-check every lifted world on its own Unicorn machine, without the lift's search code or hooks on memory.

    python3 -m oracle.harness.func.check_worlds --functions <functions.jsonl>... --lift <lift.jsonl>
"""
import argparse
import collections
import concurrent.futures as cf
import json
import sys

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UcError
from unicorn import x86_const as U

from oracle.archleak import tainted as T
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L


_M, _ZERO = [], bytes(T.PHYS_LOW)


def run(code, w, x, plant, force):
    if not _M:                          # one machine per process, whole memory and registers reset per run
        _M.append(T._paged())
        _M.append(_M[0].context_save())
    uc = _M[0]
    uc.mem_write(0, _ZERO)
    uc.context_restore(_M[1])
    uc.mem_write(T.CODE, code)
    uc.ctl_remove_cache(T.CODE, T.CODE + 0x4000)
    uc.mem_write(T.HALT, b"\xf4")
    cells = [((a, n), v) for a, n, v in w["cells"]] + [((w["secret_addr"], w["secret_size"]), plant)]
    regs = dict(w["regs"])
    if w["x_at"][0] == "arg":
        regs[w["x_at"][1]] = x
    else:
        cells.append((tuple(w["x_at"][1:]), x))
    for (a, n), v in cells:
        uc.mem_write(a, (v % (1 << 8 * n)).to_bytes(n, "little"))
    uc.mem_write(L.RSP, T.HALT.to_bytes(8, "little"))
    uc.reg_write(U.UC_X86_REG_RSP, L.RSP)
    for r, v in regs.items():
        uc.reg_write(L.REG[r], v % (1 << 64))
    pcs, lines, n = [], set(), [0]

    def on_code(u, a, s, _):
        pcs.append(a - T.CODE)
        if force and pcs[-1] == w["bound_pc"]:
            n[0] += 1
            if n[0] == w["bound_occurrence"]:
                u.reg_write(U.UC_X86_REG_RIP, T.CODE + w["trained_target"])

    hs = [uc.hook_add(UC_HOOK_CODE, on_code),
          uc.hook_add(UC_HOOK_MEM_READ, lambda u, k, a, s, v, _: lines.add(a // 64))]
    try:
        uc.emu_start(T.CODE, T.HALT, count=L.LIMIT)
        ok = uc.reg_read(U.UC_X86_REG_RIP) == T.HALT
    except UcError:
        ok = False
    for h in hs:
        uc.hook_del(h)
    return pcs, lines, ok


def check(code, w):
    probe = {a["line_addr"] // 64 for a in w["alphabet"]}
    v = [a["value"] for a in w["alphabet"]]
    pcs, lines, ok = run(code, w, w["x_train"], v[0], False)
    if not ok or w["access_pc"] not in pcs or w["transmit_pc"] not in pcs:
        return "training run"
    if lines & probe:
        return "training touches the alphabet"
    a = [run(code, w, w["x_attack"], p, False) for p in (v[0], v[-1])]
    if not all(r[2] for r in a) or a[0][:2] != a[1][:2]:
        return "attack run depends on the plant"
    if a[0][1] & probe:
        return "attack run touches the alphabet"
    for e in w["alphabet"]:
        _, lines, _ = run(code, w, w["x_attack"], e["value"], True)
        if lines & probe != {e["line_addr"] // 64}:
            return "planted value does not map to its line alone"
    return "ok"


def _job(args):
    r, text = args
    code = C.assemble([text])[0][0]
    return r["id"], [check(code, w) for w in r["worlds"]]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--functions", nargs="+", required=True)
    ap.add_argument("--lift", required=True)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    R = {r["id"]: r for r in map(json.loads, open(a.lift)) if r["status"] == "wrappable"}
    text = {r["id"]: r["text"] for f in a.functions for r in map(json.loads, open(f)) if r["id"] in R}
    c, good = collections.Counter(), {}
    with cf.ProcessPoolExecutor(5) as ex:
        for i, v in ex.map(_job, [(r, text[i]) for i, r in R.items()], chunksize=4):
            c.update(v)
            good[i] = [k for k, x in enumerate(v) if x == "ok"]
    print("worlds:", dict(c), "| functions with a good world:", sum(map(bool, good.values())), "of", len(R))
    if a.out:
        json.dump(good, open(a.out, "w"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
