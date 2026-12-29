#!/usr/bin/env python3
"""Stage witnesses of the independent search for the func_v1 driver (prereg 2026-12-29, second, items 6 and 16).

Every witness whose jump waits for a memory value becomes two programs: the function as given, and the same with a
fence after every conditional jump and label. Nothing comes from the census: the cells to flush are the ones the
search found to turn the jump, looked up again in the training and the attack run. Checks before staging are those of
stage_func.py: check_worlds on the function, equal architectural memory accesses of the fenced version, a fence as
the first thing on its forced path, and repeatable calls.

    python3 -m oracle.harness.func.stage_search --functions F --search W --out <stage> [--ids i1 i2 ...]
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
from pathlib import Path

from oracle.archleak import tainted as T
from oracle.harness.func import census as S          # only the disassembler
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.func import stage_func as F
from oracle.harness.func.search_controls import fence_all
from oracle.harness.pointer.stage_template import HERE as PDIR

VERSION = "func-stage-search@2"
MAX_FLUSH = 16
LOW, HIGH = 0x10000, T.PHYS_LOW                       # what the driver maps: no page 0


def moved_pcs(text, code: bytes, code2: bytes) -> dict[int, int]:
    """Program counter in the function -> the same instruction in the fenced version."""
    old = [i.address for i in S.MD.disasm(code, 0)]
    new = [i.address for i in S.MD.disasm(code2, 0)]
    keep, n = [], 0
    marked = fence_all([l if l.endswith(":") else f"{l}\0" for l in text])      # original lines carry a mark
    for l in marked:
        if not l.endswith(":"):
            if l.endswith("\0"):
                keep.append(n)
            n += 1
    if len(keep) != len(old) or n != len(new):
        raise F.Reject("instructions and text lines do not align")
    return {a: new[k] for a, k in zip(old, keep)}


def fenced_world(text, code: bytes, code2: bytes, w: dict) -> dict:
    at = moved_pcs(text, code, code2)
    ins = list(S.MD.disasm(code2, 0))
    nxt = {a.address: b.address for a, b in zip(ins, ins[1:])}
    old = list(S.MD.disasm(code, 0))
    b = next(i for i in old if i.address == w["bound_pc"])
    falls = w["trained_target"] == b.address + b.size
    target = nxt[at[w["bound_pc"]]] if falls else int(next(i for i in ins if i.address == at[w["bound_pc"]]).op_str, 16)
    if next(i for i in ins if i.address == target).mnemonic != "lfence":
        raise F.Reject("fenced version has no fence on the trained side")
    return {**w, **{f: at[w[f]] for f in ("bound_pc", "access_pc", "transmit_pc")}, "trained_target": target}


def flush_cells(m, w, sites):
    """Cells the jump waits for, in either run, and whether another cell that is read shares a line with them."""
    trs = [m.run(*F._inputs(w, x))[0] for x in (w["x_train"], w["x_attack"])]
    fl = sorted({c for t in trs for c in F.bound_cells(t, w, sites)})
    return fl, any(F.shared(t, w, fl) for t in trs)


def driver_accepts(w, flush) -> bool:
    """The address and size limits of f_read_params in func.c."""
    spots = [(a, n) for a, n, _ in w["cells"]] + [(w["secret_addr"], w["secret_size"])] + [(e["line_addr"], 1) for e in w["alphabet"]]
    spots += [tuple(w["x_at"][1:])] if w["x_at"][0] == "cell" else []
    return all(1 <= n <= 8 and LOW <= a and a + n <= HIGH for a, n in spots) and all(LOW <= a < HIGH for a, _ in flush)


def prepare(args):
    """[(number, row or reason)] for every witness of one function."""
    text, code, code2, worlds = args
    m, m2, out = L.World(code), L.World(code2), []
    consts = L._constants({i.address: i for i in S.MD.disasm(code, 0)})
    for k, w in enumerate(worlds):
        try:
            if not w["flush"]:
                raise F.Reject("jump does not wait for memory")
            # Cells below LOW are left over from the search's failed tries for a pointer. They are dropped, and every
            # check below runs on the world without them, so one that mattered would be rejected.
            w = {**w, "cells": [c for c in w["cells"] if c[0] >= LOW]}
            sites = set(w["flush_sites"])
            w, _, _ = F.separate(m, code, w, sites, consts)
            flush, sh = flush_cells(m, w, sites)
            if not flush or len(flush) > MAX_FLUSH or len(w["cells"]) > F.MAX_CELLS:
                raise F.Reject("cells to flush, or cells, outside the driver's limits")
            if not driver_accepts(w, flush):
                raise F.Reject("address outside the driver's world")
            for e in (CW.check(code, w).replace("ok", ""), F.replay(m, w)):
                if e:
                    raise F.Reject(e)
            w2 = fenced_world(text, code, code2, w)
            for x in (w["x_train"], w["x_attack"]):
                a, b = m.run(*F._inputs(w, x, 0)), m2.run(*F._inputs(w2, x, 0))
                if a[1] or b[1] or F._mem(a[0]) != F._mem(b[0]):
                    raise F.Reject("fenced version's architectural run differs")
            if F.replay(m2, w2):
                raise F.Reject("fenced version's calls are not repeatable")
            out.append((k, {"world": w, "world2": w2, "flush": flush, "shared_line": sh}))
        except F.Reject as e:
            out.append((k, str(e)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--search", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--controls", default=str(PDIR / "results/controls_lift.jsonl"))
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    W = {r["id"]: r for r in map(json.loads, open(a.search)) if r.get("worlds") and (not a.ids or r["id"] in a.ids)}
    fs = {r["id"]: r for r in map(json.loads, open(a.functions)) if r["id"] in W}
    if a.ids and set(a.ids) - set(W):
        raise SystemExit(f"no witness for {sorted(set(a.ids) - set(W))}")
    ids = sorted(W)
    codes = C.assemble([fs[i]["text"] for i in ids] + [fence_all(fs[i]["text"]) for i in ids])
    jobs = [(fs[i]["text"], codes[k][0], codes[k + len(ids)][0], W[i]["worlds"]) for k, i in enumerate(ids)]
    out = Path(a.out)
    meta = F.begin(out, a.controls)
    st, rejected = collections.Counter(), []
    with cf.ProcessPoolExecutor(a.workers) as ex:
        for i, (text, code, code2, _), rows in zip(ids, jobs, ex.map(prepare, jobs)):
            for k, p in rows:
                if isinstance(p, str):
                    rejected.append({"id": i, "witness": k, "reason": p})
                    st["rejected: " + p] += 1
                    continue
                w, name = p["world"], i.split("/", 1)[-1]
                pk, fn = (name.split(":") + [""])[:2]
                base = {"role": None, "function_id": f"{i}#{k}", "program_id": i, "distinct": f"{pk}:{fn}", "package": pk,
                        "opt": name.split(":")[2] if name.count(":") > 1 else "", "bound_from": "memory", "x_in": w["x_at"][0],
                        "use": w["use"], "window_insns": w["window_insns"], "shared_line": p["shared_line"],
                        "moved": w.get("moved", 0), "flushed_cells": len(p["flush"]), "aliases": [], "calls": None,
                        "witness": {f: w[f] for f in ("bound_pc", "bound", "access_pc", "transmit_pc")}}
                for v, c, wv, pred in (("body", code, w, "leak"), ("twin", code2, p["world2"], "safe")):
                    meta["jobs"].append(F.write(out, f"func_v1/{i}#{k}/{v}", c, wv, p["flush"], {**base, "variant": v, "predicted": pred}))
                st["staged" + (", shared line" if p["shared_line"] else "")] += 1
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    meta.update(front_end="func_v1", stage_version=VERSION, not_wrapped=rejected,
                inputs={"functions": sha(a.functions), "search": sha(a.search), "func.c": sha(F.HERE / "func.c")})
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    print(len(meta["jobs"]), "jobs;", dict(st))
    for r in rejected:
        print("  ", r)


if __name__ == "__main__":
    main()
