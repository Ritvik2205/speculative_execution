#!/usr/bin/env python3
"""Stage the layout sweep and the one-edit counterfactuals of leaking functions (Mac side; prereg
amendment 2026-12-23, third).

Part A: programs that ran with a moved object, now with it at other offsets in its cache line.
Part B: one program per distinct leaking function, its fenced twin, and variants that differ from it by
one inserted instruction. Predictions are recorded, never used as labels.
Part C (amendment 2026-12-23, fourth), with --early and alone: the parents, their twins and every fence
variant, with two more leak sides whose fence comes before the bound is first read.

    python3 -m oracle.harness.func.stage_edits --functions F --lift L --result functions.json --out <stage> [--early]
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import gc
import hashlib
import json
import random
from pathlib import Path

from oracle.archleak import tainted as T
from oracle.harness.func import census as S
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.func import stage_func as F
from oracle.harness.pointer.stage_template import HERE as PDIR

VERSION = "func-edits@4"             # @1 (run 261223_173217) ended the window at the transmit pc's first run; @3 adds EARLY; @4 PAIRS
SEED = 20261223
OFFSETS = range(0, 64, 8)
SAFE = ("fence_pre", "fence_mid", "mask_ok", "fence_entry_mid")
LEAK = ("fence_post", "fence_else", "mask_wide", "mask_reg", "fence_entry_post")
EARLY = ("fence_load", "fence_entry")   # leak
PAIRS = {"fence_entry_mid": ("fence_entry", "fence_mid"), "fence_entry_post": ("fence_entry", "fence_post")}   # safe, leak
FENCE = "\tlfence"
GPR = {r: r for r in "rax rbx rcx rdx rsi rdi rbp r8 r9 r10 r11 r12 r13 r14 r15".split()}
GPR.update({"e" + r[1:]: r for r in list(GPR) if not r[1].isdigit()})
GPR.update({r + s: r for r in list(GPR) if r[1].isdigit() for s in "dwb"})
GPR.update({f"{x}{s}": f"r{x}x" for x in "abcd" for s in "xlh"})
GPR.update({"si": "rsi", "sil": "rsi", "di": "rdi", "dil": "rdi", "bp": "rbp", "bpl": "rbp"})


class Machine(L.World):
    """One emulator for many programs: only the code changes between them."""

    def load(self, code: bytes) -> "Machine":
        self.uc.mem_write(T.CODE, code + bytes(64))
        self.uc.ctl_remove_cache(T.CODE, T.CODE + 0x4000)
        return self


def pcs_of(code: bytes) -> list[int]:
    return [i.address for i in S.MD.disasm(code, 0)]


def insert(text: list[str], k: int, line: str) -> list[str]:
    """`line` directly before instruction k, after any label on it."""
    at = F.insn_lines(text)
    j = at[k] if k < len(at) else len(text)
    return text[:j] + [line] + text[j:]


def moved_world(w: dict, q: list[int], pcs: list[int], k: int) -> dict:
    """The world with program counters moved past an instruction inserted at index k (q: new pcs)."""
    ix = {f: pcs.index(w[f]) for f in ("bound_pc", "access_pc", "transmit_pc", "trained_target")}
    new = {f: q[i + (i >= k)] for f, i in ix.items()}
    if ix["trained_target"] == k:                    # the inserted instruction is the first on that side
        new["trained_target"] = q[k]
    return {**w, **new}


def forced(m, w, plant):
    return m.run(*F._inputs(w, w["x_attack"], plant), None,
                 (w["bound_pc"], w["bound_occurrence"], w["trained_target"]))[0]


def at_offset(m: L.World, code: bytes, w0: dict, sites, consts, d: int) -> tuple[dict, list, bool]:
    """The lift's world with the object that holds the bound moved by d bytes (as stage_func.separate)."""
    tr, _ = m.run(*F._inputs(w0, w0["x_train"]))
    (a0, *more) = {(a + L.OBJ_STEP // 2) // L.OBJ_STEP * L.OBJ_STEP
                   for a, _ in F.bound_cells(tr, w0, sites) if L.OBJ <= a < L.OBJ_END}
    if more:
        raise F.Reject("bound cells in more than one object")
    mv = lambda a: a + d if a0 - L.OBJ_STEP // 2 <= a < a0 + L.OBJ_STEP // 2 else a
    w = {**w0, "regs": {r: mv(v) for r, v in w0["regs"].items()},
         "cells": [[mv(a), n, mv(v) if n == 8 else v] for a, n, v in w0["cells"]],
         "x_at": w0["x_at"] if w0["x_at"][0] == "arg" else ["cell", mv(w0["x_at"][1]), w0["x_at"][2]], "moved": d}
    st = forced(m, w, None)
    ib = [i for i, e in enumerate(st) if e == ("pc", w["bound_pc"])][w["bound_occurrence"] - 1]
    w["secret_addr"] = st[L._at(st, w["access_pc"], ib)][1]
    tr, _ = m.run(*F._inputs(w, w["x_train"]))
    flush = F.bound_cells(tr, w, sites)
    sec = set(range(w["secret_addr"], w["secret_addr"] + w["secret_size"]))
    spot = ("arg", w["x_at"][1]) if w["x_at"][0] == "arg" else ("cell", tuple(w["x_at"][1:]))
    if (e := CW.check(code, w)) != "ok" or (e := F.replay(m, w)):
        raise F.Reject(e)
    if L._in_bounds(m, {}, w["regs"], {(a, n): v for a, n, v in w["cells"]}, spot, sec, consts):
        raise F.Reject("the secret is reachable in bounds")
    return w, flush, F.shared(tr, w, flush)


def fence_in_window(tr, w, flush, pc) -> bool:
    """The instruction at pc runs after the flushed bound is loaded and before the transmit."""
    ib = [i for i, e in enumerate(tr) if e == ("pc", w["bound_pc"])][w["bound_occurrence"] - 1]
    ia = next(i for i in range(ib, len(tr)) if tr[i] == ("pc", w["access_pc"]))    # in a loop the transmit's
    it = next(i for i in range(ia, len(tr)) if tr[i] == ("pc", w["transmit_pc"]))   # pc can also run before the access
    fl = {a for a, _ in flush}
    i0 = max((i for i in range(ib) if tr[i][0] == "r" and tr[i][1] in fl), default=ib)
    return ("pc", pc) in tr[i0:it]


def first_read(tr, w, flush) -> int:
    """Index in the trace of the first read of a flushed line."""
    fl = {a // 64 for a, _ in flush}
    return next(i for i, e in enumerate(tr) if e[0] == "r" and e[1] // 64 in fl)


def fence_before_bound(tr, w, flush, pc) -> bool:
    """The instruction at pc runs, and up to the transmit only before any flushed line is read. A fence after
    such a read would wait for the line, and the bound would then be cached when it is loaded."""
    ia = next(i for i, e in enumerate(tr) if e == ("pc", w["access_pc"]) and i > first_read(tr, w, flush))
    it = next(i for i in range(ia, len(tr)) if tr[i] == ("pc", w["transmit_pc"]))
    at = [i for i in range(it) if tr[i] == ("pc", pc)]
    return bool(at) and at[-1] < first_read(tr, w, flush)


def fences(text, code, w, flush, twin) -> tuple[dict, dict]:
    ins = list(S.MD.disasm(code, 0))
    pcs = [i.address for i in ins]
    b = ins[pcs.index(w["bound_pc"])]
    fall, target = b.address + b.size, int(b.op_str, 16)
    other = fall if w["trained_target"] == target else target
    at = {"fence_pre": pcs.index(w["access_pc"]), "fence_mid": pcs.index(w["transmit_pc"]),
          "fence_post": pcs.index(w["transmit_pc"]) + 1, "fence_else": pcs.index(other)}
    good, out, v0 = {}, {}, w["alphabet"][0]["value"]
    tr = forced(L.World(code), w, v0)
    at["fence_load"] = pcs.index(next(e[1] for e in tr[first_read(tr, w, flush)::-1] if e[0] == "pc"))
    at["fence_entry"] = int(ins[0].mnemonic == "endbr64")
    for (kind, k), c in zip(at.items(), C.assemble([insert(text, k, FENCE) for k in at.values()])):
        c = c[0]
        q = pcs_of(c)
        w2 = moved_world(w, q, pcs, k)
        m = L.World(c)
        if c == twin:
            out[kind] = "same program as the twin"
        elif c in [g["code"] for g in good.values()]:
            out[kind] = "same program as another variant"
        elif fence_in_window(forced(m, w2, v0), w2, flush, q[k]) != (kind in SAFE):
            out[kind] = "fence is on the wrong side of the window"
        elif kind in EARLY and not fence_before_bound(forced(m, w2, v0), w2, flush, q[k]):
            out[kind] = "fence does not run before the bound is first read"
        elif (e := CW.check(c, w2)) != "ok" or (e := F.replay(m, w2)):
            out[kind] = e
        else:
            good[kind] = {"code": c, "world": w2, "edit": {"before_insn": k, "new": FENCE.strip()}}
    return good, out


def fence_pairs(text, code, w, flush, good) -> tuple[dict, dict]:
    """Two fences in one program: at the entry, and in the window or after it. Built from the single-fence variants."""
    pcs, v0, new, out = pcs_of(code), w["alphabet"][0]["value"], {}, {}
    for kind, (a, b) in PAIRS.items():
        if a not in good or b not in good:
            out[kind] = f"no {a if a not in good else b}"
            continue
        i, k = good[a]["edit"]["before_insn"], good[b]["edit"]["before_insn"]
        c = C.assemble([insert(insert(text, k, FENCE), i, FENCE)])[0][0]
        w1, q1 = good[a]["world"], pcs_of(good[a]["code"])
        q = pcs_of(c)
        w2 = moved_world(w1, q, q1, k + 1)                 # the entry fence moved every later instruction by one
        m = L.World(c)
        tr = forced(m, w2, v0)
        if i >= k or len(q) != len(pcs) + 2:
            out[kind] = "the two fences are not in order"
        elif not fence_before_bound(tr, w2, flush, q[i]) or fence_in_window(tr, w2, flush, q[k + 1]) != (kind in SAFE):
            out[kind] = "a fence is on the wrong side of the window"
        elif (e := CW.check(c, w2)) != "ok" or (e := F.replay(m, w2)):
            out[kind] = e
        else:
            new[kind] = {"code": c, "world": w2, "edit": [{"before_insn": k, "new": FENCE.strip()}, {"before_insn": i, "new": FENCE.strip()}]}
    return new, out


def masks(i, text, code, w) -> tuple[dict, dict]:
    ins = list(S.MD.disasm(code, 0))
    pcs = [x.address for x in ins]
    m = Machine(code)
    vals, probe = [a["value"] for a in w["alphabet"]], {a["line_addr"] // 64 for a in w["alphabet"]}
    tr = forced(m, w, vals[0])
    ib = [k for k, e in enumerate(tr) if e == ("pc", w["bound_pc"])][w["bound_occurrence"] - 1]
    side = []                                                      # trained side, up to the access
    for e in tr[ib + 1:]:
        if e[0] == "pc" and e[1] not in side:
            side.append(e[1])
        if e == ("pc", w["access_pc"]):
            break
    names = [x.reg_name(r) for x in ins if x.address in side for o in x.operands
             for r in ((o.reg,) if o.type == 1 else (o.mem.base, o.mem.index) if o.type == 3 else ()) if r]
    regs = sorted({GPR[n] for n in names if n in GPR})
    base = {}
    for x in dict.fromkeys([w["x_train"], *range(L.SWEEP)]):
        t, fault = m.load(code).run(*F._inputs(w, x, 0))
        base[x] = ([e[1] for e in t if e[0] == "pc"], F._mem(t), fault)
    rng = random.Random(f"{SEED}:{i}")

    def keeps(c, w2, q, k):
        """Every swept X runs as in the parent: same path, same memory accesses."""
        for x, (path, mem, fault) in base.items():
            t, f2 = m.run(*F._inputs(w2, x, 0))
            if f2 != fault or F._mem(t) != mem or \
                    [e[1] for e in t if e[0] == "pc" and e[1] != q[k]] != [q[n + (n >= k)] for n in map(pcs.index, path)]:
                return False
        return True

    def ok(kind, k, c):
        q = pcs_of(c)
        if len(q) != len(pcs) + 1:
            return None
        w2 = moved_world(w, q, pcs, k)
        m.load(c)
        if kind == "mask_ok":
            runs = [forced(m, w2, vals[0]), forced(m, w2, vals[-1])]
            if runs[0] != runs[1]:
                return None
            runs += [forced(m, w2, v) for v in vals[1:-1]]
            if any(r != runs[0] for r in runs) or {e[1] // 64 for e in runs[0] if e[0] == "r"} & probe:
                return None
        elif CW.check(c, w2) != "ok":
            return None
        if not keeps(c, w2, q, k) or F.replay(m, w2):
            return None
        return {"code": c, "world": w2}

    best: dict = {}
    line = lambda r, n: f"\tandq\t${(1 << n) - 1:#x}, %{r}"
    for pc in rng.sample(side, len(side)):
        k = pcs.index(pc)
        spec = [(r, n) for r in regs for n in range(1, 32)]
        asm = dict(zip(spec, C.assemble([insert(text, k, line(r, n)) for r, n in spec])))
        first = lambda kind, tries: next(((s, g) for s in tries if asm[s] and (g := ok(kind, k, asm[s][0]))), None)
        for r, n in rng.sample(spec, len(spec)):
            if not asm[r, n] or not (g := ok("mask_ok", k, asm[r, n][0])):
                continue
            got = {"mask_ok": ((r, n), g)}
            got["mask_wide"] = first("mask_wide", [(r, z) for z in rng.sample(range(n + 1, 32), 31 - n)])
            got["mask_reg"] = first("mask_reg", [(z, n) for z in rng.sample(regs, len(regs)) if z != r])
            got = {kind: {**v[1], "edit": {"before_insn": k, "new": line(*v[0]).strip()}} for kind, v in got.items() if v}
            if "mask_wide" in got and len(got) > len(best):
                best = got
            if len(best) == 3:
                return best, {}
    return best, {kind: "no place, register and constant pass" for kind in ("mask_ok", "mask_wide", "mask_reg") if kind not in best}


def prepare(args) -> dict:
    """Everything one function contributes; offsets is empty, or the list to stage."""
    r, text, offsets, parent, *early = args
    gc.collect()                                   # emulators of the last function; they slow every fork
    code = C.assemble([text])[0][0]
    _, p = F.prepare((r, text, code))
    w = p["world"]
    out = {"id": r["id"], "offsets": {}, "left_out": {}, "variants": {}}
    twin = C.assemble([p["twin_text"]])[0][0]

    def pair(w, flush, sh):
        w2 = F.check_twin((code, twin, w))
        if isinstance(w2, str):
            raise F.Reject(w2)
        return {"flush": flush, "shared_line": sh, "body": {"code": code, "world": w}, "twin": {"code": twin, "world": w2}}
    if offsets:
        ch, _ = S.chains(code)
        key = lambda c: (c["bound_pc"], c["access_pc"], c["transmit_pc"])
        sites = {key(c): set(c["bound_sites"]) for c in ch}[key(w)]
        w0 = next(x for x in r["worlds"] if key(x) == key(w) and x["x_attack"] == w["x_attack"] and x["x_train"] == w["x_train"])
        consts = L._constants({i.address: i for i in S.MD.disasm(code, 0)})
        for d in offsets:
            try:
                out["offsets"][d] = pair(*at_offset(L.World(code), code, w0, sites, consts, d))
            except F.Reject as e:
                out["left_out"][f"offset {d}"] = str(e)
    if parent:
        out["parent"] = pair(w, p["flush"], p["shared_line"])
        f = fences(text, code, w, p["flush"], twin)
        for good, bad in (f, fence_pairs(text, code, w, p["flush"], f[0]) if early else masks(r["id"], text, code, w)):
            out["variants"].update(good)
            out["left_out"].update(bad)
    return out


def parents(rows: list[dict]) -> list[str]:
    """One leaking program per distinct function: -O2 first, then the first id."""
    pick: dict = {}
    for f in sorted((f for f in rows if f["result"] == "leak"), key=lambda f: (f["distinct"], f["opt"] != "-O2", f["function"])):
        pick.setdefault(f["distinct"], f["function"])
    return list(pick.values())


def parents_per_compiler(rows: list[dict], n: int, seed: int) -> list[str]:
    """At most n leaking programs per distinct function, drawn by seed, compilers in turn (opt is `gcc-O2`, `clang-O0`, ...)."""
    by: dict = collections.defaultdict(list)
    for f in rows:
        if f["result"] == "leak":
            by[f["distinct"]].append(f)
    out = []
    for d, fs in sorted(by.items()):
        rng = random.Random(f"{seed}:{d}")
        left: dict = collections.defaultdict(list)
        for f in rng.sample(sorted(fs, key=lambda f: f["function"]), len(fs)):
            left[f["opt"].split("-")[0]].append(f["function"])
        turn = sorted(((k, c, i) for c, ids in left.items() for k, i in enumerate(ids)), key=lambda t: (t[0], -len(left[t[1]]), t[1]))
        out += [i for *_, i in turn[:n]]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--lift", "--result", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--controls", default=str(PDIR / "results/controls_lift.jsonl"))
    ap.add_argument("--early", action="store_true", help="part C only")
    ap.add_argument("--per-function", type=int, default=0,
                    help="at most this many programs per function, compilers in turn, and no part A (2026-12-24, second, item 5)")
    ap.add_argument("--seed", type=int, default=20261224, help="for --per-function")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    rows = {f["function"]: f for f in json.loads(Path(a.result).read_text())["functions"]}
    par = set(parents_per_compiler(list(rows.values()), a.per_function, a.seed) if a.per_function else parents(list(rows.values())))
    todo = {i: ([0] if f["moved"] else []) for i, f in rows.items() if f["moved"] or i in par}
    for i in par:
        if rows[i]["moved"]:
            todo[i] = [d for d in OFFSETS if d != rows[i]["moved"]]
    if a.early or a.per_function:
        todo = {i: [] for i in par}
    R = {r["id"]: r for r in map(json.loads, open(a.lift)) if r["id"] in todo}
    T_ = {r["id"]: r["text"] for r in map(json.loads, open(a.functions)) if r["id"] in todo}
    out = Path(a.out)
    meta = F.begin(out, a.controls)
    with cf.ProcessPoolExecutor(a.workers) as ex:              # parents first: they take longest
        order = sorted(todo, key=lambda i: (i not in par, i))
        done = list(ex.map(prepare, [(R[i], T_[i], todo[i], i in par, *([True] if a.early else [])) for i in order]))
    st, left, part = collections.Counter(), {}, "C" if a.early else "B"
    for p in done:
        i, f = p["id"], rows[p["id"]]
        left.update({f"{i} {k}": v for k, v in p["left_out"].items()})

        def put(part, variant, x, q, moved):
            meta["jobs"].append(F.write(out, f"func_v1/{i}/{variant}", x["code"], x["world"], q["flush"], {
                "role": None, "part": part, "function_id": i, "variant": variant, "offset": moved,
                "predicted": "safe" if variant.endswith("twin") or variant in SAFE else "leak" if part != "A" else None,
                "edit": x.get("edit"), "shared_line": q["shared_line"],
                **{k: f[k] for k in ("distinct", "package", "opt", "bound_from", "x_in", "use", "window_insns", "calls")}}))
            st[part, variant if part != "A" else f"offset {moved} {variant.split('_')[1]}"] += 1
        for d, q in p["offsets"].items():
            for side in ("body", "twin"):
                put("A", f"off{d}_{side}", q[side], q, d)
        if "parent" in p:
            q = p["parent"]
            if (q["body"]["world"].get("moved", 0), q["shared_line"]) != (f["moved"], f["shared_line"]):
                raise SystemExit(f"{i}: the parent's world is not the first run's")
            for side in ("body", "twin"):
                put(part, side, q[side], q, f["moved"])
            for kind in (*SAFE, *LEAK, *(EARLY if a.early else ())):
                if kind in p["variants"]:
                    put(part, kind, p["variants"][kind], q, f["moved"])
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    meta.update(front_end="func_v1", stage_version=VERSION, left_out=left,
                inputs={"functions": sha(a.functions), "lift": sha(a.lift), "result": sha(a.result),
                        "func.c": sha(F.HERE / "func.c")})
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    print(f"{len(meta['jobs'])} jobs; jobs.json sha256 {sha(out / 'jobs.json')}")
    for k, v in sorted(st.items()):
        print(f"  {v:4d}  {k[0]} {k[1]}")
    for k, v in left.items():
        print("  left out:", k, "-", v)


if __name__ == "__main__":
    main()
