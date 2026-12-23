#!/usr/bin/env python3
"""Stage whole functions for front end `func_v1` on the i5 (Mac side; prereg amendment 2026-12-23, second).

Per lifted function: one world (memory bound first, then the shortest window), the function as
compiled, and its twin with one `lfence` at the start of the bound's trained side. Every program is
checked on the emulator before it is staged:
  - check_worlds.check on the function (training, attack, every planted value);
  - the twin's architectural runs make the same memory accesses as the function's;
  - the harness call sequence (training calls, attack call, cells rewritten before each) gives the same
    trace in every repetition, with writes of earlier calls left in place.
The cells the bound waits for are flushed, which evicts their whole cache line. If another cell the
trained path reads lies in that line, the object holding the bound is moved by a multiple of 8 bytes
until they are in different lines; if no move does it, the function is staged as it is and
marked `shared_line`.

    python3 -m oracle.harness.func.stage_func --functions F --lift L --out <stage>
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import re
import shutil
from pathlib import Path

from oracle.archleak import tainted as T
from oracle.harness.func import census as S
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import lift as L
from oracle.harness.pointer import stage as ST
from oracle.harness.pointer.stage_template import HERE as PDIR

HERE = Path(__file__).resolve().parent
VERSION = "func-stage@1"
MAX_CELLS = 512

CTL = """	movl	(%rdi), %eax
	cmpq	%rax, %rsi
	jae	.L1
{mask}	movq	64(%rdi), %rax
	movq	(%rax,%rsi,8), %rax
	movq	(%rax), %rax
.L1:
	ret"""
CTL_OBJ, CTL_TAB = 0x312000, 0x314000


class Reject(Exception):
    pass


def insn_lines(text: list[str]) -> list[int]:
    return [i for i, l in enumerate(text) if not l.endswith(":")]


def fence(text: list[str], code: bytes, w: dict) -> list[str]:
    """The function's text with one lfence at the start of the bound's trained side."""
    pcs = [i.address for i in S.MD.disasm(code, 0)]
    lines = insn_lines(text)
    if len(pcs) != len(lines) or w["trained_target"] not in pcs:
        raise Reject("instructions and text lines do not align")
    k = lines[pcs.index(w["trained_target"])]
    return text[:k] + ["\tlfence"] + text[k:]


def twin_world(code: bytes, code2: bytes, w: dict) -> dict:
    """The function's world with its program counters moved to the twin's."""
    pcs, p2 = ([i.address for i in S.MD.disasm(c, 0)] for c in (code, code2))
    k = pcs.index(w["trained_target"])
    a, b = ([i.mnemonic for i in S.MD.disasm(c, 0)] for c in (code, code2))
    if b != a[:k] + ["lfence"] + a[k:]:
        raise Reject("twin is not the function plus one lfence")
    new = lambda pc: p2[pcs.index(pc) + (pcs.index(pc) >= k)]
    return {**w, **{f: new(w[f]) for f in ("bound_pc", "access_pc", "transmit_pc")}, "trained_target": p2[k]}


def _inputs(w, x, plant=None):
    regs, cells = dict(w["regs"]), {(a, n): v for a, n, v in w["cells"]}
    if w["x_at"][0] == "arg":
        regs[w["x_at"][1]] = x
    else:
        cells[tuple(w["x_at"][1:])] = x
    if plant is not None:
        cells[w["secret_addr"], w["secret_size"]] = plant
    return regs, cells


def _mem(tr):
    return [e for e in tr if e[0] != "pc"]


def bound_cells(tr, w, sites) -> list[tuple[int, int]]:
    """(address, size) last read at each site before the mistrained occurrence of the bound."""
    ib = [i for i, e in enumerate(tr) if e == ("pc", w["bound_pc"])][w["bound_occurrence"] - 1]
    out, pc = {}, None
    for e in tr[:ib]:
        if e[0] == "pc":
            pc = e[1]
        elif e[0] == "r" and pc in sites and not L.STACK_LO <= e[1] < T.STACK:
            out[pc] = (e[1], e[2])
    return sorted(set(out.values()))


def shared(tr, w, flush) -> bool:
    """Another cell read before the transmit lies in a flushed line."""
    fl = {a // 64 for a, _ in flush}
    it = next((i for i in range(len(tr) - 1, -1, -1) if tr[i] == ("pc", w["transmit_pc"])), len(tr))
    return any(e[0] == "r" and e[1] // 64 in fl and (e[1], e[2]) not in flush for e in tr[:it]) or \
        w["secret_addr"] // 64 in fl


def separate(m: L.World, code: bytes, w: dict, sites, consts) -> tuple[dict, list, bool]:
    regs, cells = _inputs(w, w["x_train"])
    tr, _ = m.run(regs, cells)
    flush = bound_cells(tr, w, sites)
    if not flush or not shared(tr, w, flush):
        return w, flush, False
    for a0 in {a for a, _ in flush if L.OBJ <= a < L.OBJ_END}:
        base = (a0 + L.OBJ_STEP // 2) // L.OBJ_STEP * L.OBJ_STEP
        inside = lambda a: base - L.OBJ_STEP // 2 <= a < base + L.OBJ_STEP // 2
        for d in range(8, 64, 8):
            mv = lambda a: a + d if inside(a) else a
            w2 = {**w, "regs": {r: mv(v) for r, v in w["regs"].items()},
                  "cells": [[mv(a), n, mv(v) if n == 8 else v] for a, n, v in w["cells"]],
                  "x_at": w["x_at"] if w["x_at"][0] == "arg" else ["cell", mv(w["x_at"][1]), w["x_at"][2]]}
            r2, c2 = _inputs(w2, w2["x_attack"])
            st, _ = m.run(r2, c2, None, (w["bound_pc"], w["bound_occurrence"], w["trained_target"]))
            ib = [i for i, e in enumerate(st) if e == ("pc", w["bound_pc"])]
            ja = L._at(st, w["access_pc"], ib[w["bound_occurrence"] - 1]) if len(ib) >= w["bound_occurrence"] else None
            if ja is None:
                continue
            w2["secret_addr"] = st[ja][1]
            r1, c1 = _inputs(w2, w2["x_train"])
            t2, fault = m.run(r1, c1)
            if fault:
                continue
            f2 = bound_cells(t2, w2, sites)
            if shared(t2, w2, f2):
                continue
            sec = set(range(w2["secret_addr"], w2["secret_addr"] + w2["secret_size"]))
            spot = ("arg", w2["x_at"][1]) if w2["x_at"][0] == "arg" else ("cell", tuple(w2["x_at"][1:]))
            if CW.check(code, w2) == "ok" and not L._in_bounds(m, {}, w2["regs"], {(a, n): v for a, n, v in w2["cells"]}, spot, sec, consts):
                return {**w2, "moved": d}, f2, False
    return w, flush, True


def replay(m: L.World, w: dict, rounds: int = 3) -> str:
    """Emulate the driver's calls without clearing memory between them; every call must repeat its first trace."""
    v = w["alphabet"][0]["value"]
    want = {}
    for x in (w["x_train"], w["x_attack"]):
        want[x], fault = m.run(*_inputs(w, x, v))
        if fault:
            return f"faults: {fault}"
    keep, orig = {}, m.run
    for call in range(6 * rounds):
        x = w["x_attack"] if call % 6 == 5 else w["x_train"]
        regs, cells = _inputs(w, x, v)
        tr, fault = orig(regs, {**keep, **cells})
        if fault or tr != want[x]:
            return "a call depends on what an earlier call left in memory"
        for e in tr:                                       # carry every written range into the next call
            if e[0] == "w" and e[1] + e[2] <= T.PHYS_LOW and (e[1], e[2]) not in cells:
                keep[e[1], e[2]] = int.from_bytes(m.uc.mem_read(e[1], e[2]), "little")
    return ""


def params(w: dict, flush) -> str:
    u = lambda v, n=8: v & ((1 << 8 * n) - 1)
    arg = w["x_at"][0] == "arg"
    ls = ["mode func regs " + " ".join(f"{u(w['regs'][r]):x}" for r in S.ARGS), f"cells {len(w['cells'])}"]
    ls += [f"{a:x} {n} {u(v, n):x}" for a, n, v in w["cells"]]
    ls += [f"x {S.ARGS.index(w['x_at'][1])} 0 0 {u(w['x_train']):x} {u(w['x_attack']):x}" if arg else
           f"x -1 {w['x_at'][1]:x} {w['x_at'][2]} {u(w['x_train']):x} {u(w['x_attack']):x}",
           f"secret {w['secret_addr']:x} {w['secret_size']}", f"flush {len(flush)}"]
    ls += [f"{a:x}" for a, _ in flush] + [f"K {w['K']}"]
    ls += [f"{u(e['value']):x} {e['line_addr']:x}" for e in w["alphabet"]]
    return "\n".join(ls) + "\n"


def write(out: Path, jid: str, code: bytes, w: dict, flush, extra: dict) -> dict:
    b = re.sub(r"[^A-Za-z0-9_.-]", "_", jid)
    d = out / "programs" / b
    d.mkdir(parents=True)
    rows = [code[i:i + 16] for i in range(0, len(code), 16)]
    (d / "victim.s").write_text(".text\n.p2align 12\n.globl gadget\n.type gadget, @function\ngadget:\n" +
                                "".join("\t.byte " + ", ".join(f"{x:#04x}" for x in r) + "\n" for r in rows) +
                                '.section .note.GNU-stack,"",@progbits\n')
    (d / "syms.s").write_text("/* world symbols are absolute addresses inside the bytes */\n")
    (d / "params.txt").write_text(params(w, flush))
    return {"id": jid, "b": b, "K": w["K"], "needs_page0": False, "mode": "func", "transmit_kind": "load",
            "lift_broken": False, "template": "func_v1", "code_sha256": hashlib.sha256(code).hexdigest(), **extra}


def prepare(args):
    """(id, row or reason): the chosen world, both programs, checked."""
    r, text, code = args
    ch, _ = S.chains(code)
    sites = {(c["bound_pc"], c["access_pc"], c["transmit_pc"]): set(c["bound_sites"]) for c in ch}
    consts = L._constants({i.address: i for i in S.MD.disasm(code, 0)})
    ws = sorted(r["worlds"], key=lambda w: (w["bound_from"] != "memory", w["window_insns"]))
    m, why = L.World(code), []
    for w in ws:
        try:
            if len(w["cells"]) > MAX_CELLS:
                raise Reject("too many cells")
            w, flush, sh = separate(m, code, w, sites[w["bound_pc"], w["access_pc"], w["transmit_pc"]], consts)
            if (e := CW.check(code, w)) != "ok":
                raise Reject(e)
            if e := replay(m, w):
                raise Reject(e)
            return r["id"], {"world": w, "flush": flush, "shared_line": sh, "code": code, "twin_text": fence(text, code, w)}
        except Reject as e:
            why.append(str(e))
    return r["id"], "; ".join(sorted(set(why)))


def check_twin(args):
    """The twin's world, or the reason it is rejected."""
    code, code2, w = args
    try:
        w2 = twin_world(code, code2, w)
    except Reject as e:
        return str(e)
    m, m2 = L.World(code), L.World(code2)
    for x in (w["x_train"], w["x_attack"]):
        a, b = m.run(*_inputs(w, x, 0)), m2.run(*_inputs(w2, x, 0))
        if a[1] or b[1] or _mem(a[0]) != _mem(b[0]):
            return "twin's architectural run differs"
    st, _ = m2.run(*_inputs(w2, w2["x_attack"]), None, (w2["bound_pc"], w2["bound_occurrence"], w2["trained_target"]))
    if ("pc", w2["trained_target"]) not in st:
        return "twin's fence is not on the forced path"
    return w2


def controls(out: Path) -> list[dict]:
    """Textbook memory-bound function (must leak) and the same with a correct index mask (must not)."""
    jobs = []
    n, xa = 16, 40
    pub = 0x318000
    alphabet = [{"value": p, "line_addr": p} for p in list(L.ALPHA)[::4]]
    for name, mask, expected in (("textbook", "", "leak"), ("masked", "\tandl\t$15, %esi\n", "safe")):
        text, _ = C.victim(CTL.format(mask=mask).splitlines(), name)
        code = C.assemble([text])[0][0]
        pcs = [i.address for i in S.MD.disasm(code, 0)]
        k = 1 if mask else 0
        w = {"regs": {**{r: 0 for r in S.ARGS}, "rdi": CTL_OBJ}, "x_at": ["arg", "rsi"], "x_train": 3, "x_attack": xa,
             "cells": [[CTL_OBJ, 4, n], [CTL_OBJ + 64, 8, CTL_TAB]] + [[CTL_TAB + 8 * i, 8, pub + 64 * i] for i in range(n)],
             "secret_addr": CTL_TAB + 8 * xa, "secret_size": 8, "alphabet": alphabet, "K": len(alphabet),
             "bound_pc": pcs[2], "bound_occurrence": 1, "trained_target": pcs[3], "access_pc": pcs[4 + k],
             "transmit_pc": pcs[5 + k]}
        got = CW.check(code, w)
        want = "ok" if expected == "leak" else "planted value does not map to its line alone"
        if got != want or (e := replay(L.World(code), w)):
            raise SystemExit(f"control {name}: emulator says {got!r}")
        jobs.append(write(out, f"func_v1/ctl_{name}", code, w, [(CTL_OBJ, 4)],
                          {"role": "positive" if expected == "leak" else "negative", "expected": expected,
                           "control_kind": "load"}))
    return jobs


def begin(out: Path, controls_lift: str) -> dict:
    """A fresh stage with the driver and the gate controls; returns its jobs.json content."""
    if out.exists() and any(out.iterdir()) and not (out / "jobs.json").exists():
        raise SystemExit(f"{out} exists and is not a stage directory")           # ST.main deletes it
    ST.main(["--lift", controls_lift, "--out", str(out)])
    shutil.move(out / "pointer/pointer.c", out / "pointer/pointer_v1.c")
    (out / "pointer/pointer.c").write_text(
        "/* generated by stage_func.py: the pht_v1 driver, unchanged, plus the whole-function front end */\n"
        '#define main pointer_main\n#include "pointer_v1.c"\n#undef main\n' + (HERE / "func.c").read_text())
    meta = json.loads((out / "jobs.json").read_text())
    meta["jobs"] += controls(out)
    return meta


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--lift", "--out"):         # the census is redone here for bound_sites
        ap.add_argument(k, required=True)
    ap.add_argument("--controls", default=str(PDIR / "results/controls_lift.jsonl"))
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    out = Path(a.out)
    meta = begin(out, a.controls)
    R = {r["id"]: r for r in map(json.loads, open(a.lift)) if r["status"] == "wrappable"}
    F = {r["id"]: r for r in map(json.loads, open(a.functions)) if r["id"] in R}
    seen, st, rejected = {}, collections.Counter(), []
    ids = sorted(R)
    codes = dict(zip(ids, C.assemble([F[i]["text"] for i in ids])))          # one assembler run for all
    with cf.ProcessPoolExecutor(a.workers) as ex:
        prep = list(ex.map(prepare, [(R[i], F[i]["text"], codes[i][0]) for i in ids]))
        good = [p for _, p in prep if not isinstance(p, str)]
        for p, c in zip(good, C.assemble([p["twin_text"] for p in good])):
            p["twin"] = c[0]
        for p, w2 in zip(good, ex.map(check_twin, [(p["code"], p["twin"], p["world"]) for p in good])):
            p["twin_world"] = w2
        for i, p in prep:
            p = p if isinstance(p, str) or not isinstance(p["twin_world"], str) else p["twin_world"]
            r = R[i]
            if isinstance(p, str):
                rejected.append({"id": i, "reason": p})
                st["rejected: " + p] += 1
                continue
            w = p["world"]
            key = hashlib.sha256(p["code"] + params(w, p["flush"]).encode()).hexdigest()
            if key in seen:                       # same bytes, same world: one run serves both
                seen[key]["aliases"].append(i)
                st["same program and world as another"] += 1
                continue
            name = re.sub(r"\.(isra|constprop|part|cold).*", "", r["function"])
            base = {"role": None, "function_id": i, "distinct": f"{r['package']}:{name}", "package": r["package"],
                    "opt": r["opt"], "bound_from": w["bound_from"], "x_in": w["x_at"][0], "use": w["use"],
                    "window_insns": w["window_insns"], "shared_line": p["shared_line"], "moved": w.get("moved", 0),
                    "flushed_cells": len(p["flush"]), "aliases": [], "calls": r["calls"]}
            j = write(out, f"func_v1/{i}/body", p["code"], w, p["flush"], {**base, "variant": "body", "predicted": "leak"})
            seen[key] = j
            meta["jobs"] += [j, write(out, f"func_v1/{i}/twin", p["twin"], p["twin_world"], p["flush"],
                                      {**base, "variant": "twin", "predicted": "safe"})]
            st[f"staged, {w['bound_from']} bound, X in {w['x_at'][0]}" + (", shared line" if p["shared_line"] else "")] += 1
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    meta.update(front_end="func_v1", stage_version=VERSION, not_wrapped=rejected,
                inputs={"functions": sha(a.functions), "lift": sha(a.lift), "func.c": sha(HERE / "func.c")})
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    body = [j for j in meta["jobs"] if j.get("variant") == "body"]
    print(f"{len(meta['jobs'])} jobs, {len(body)} functions, {len({j['distinct'] for j in body})} distinct, "
          f"{len({j['package'] for j in body})} packages; moved {sum(j['moved'] > 0 for j in body)}")
    for k, v in st.most_common():
        print(f"  {v:4d}  {k}")


if __name__ == "__main__":
    main()
