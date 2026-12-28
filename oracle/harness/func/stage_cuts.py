#!/usr/bin/env python3
"""Stage chain-cut edits of leaking whole functions (Mac side; prereg 2026-12-28, second, item 2b and 2c).

Per program: the function, its fenced twin, and up to four variants that differ from it in one register:
  cut_access    an address register of the access is another register      predicted safe
  cut_transmit  an address register of the transmit is another register   predicted safe
  cut_chain     one register mention in any instruction that runs between the mispredicted
                bound and the transmit is another register                predicted safe (@2, item 15)
  rewire_off    a register anywhere else is changed the same way          predicted leak
No variant holds a fence, and all have the parent's opcodes. Predictions are recorded, never used as labels.

Every variant must pass here first:
  all      training and attack runs return, take the parent's path, do not depend on the plant, touch no probe
           line, and the driver's call sequence replays;
  cut_*    the mispredicted run is the same for every planted value and touches no probe line, and the program
           analysis (v58/detect/analysis.py) finds no open chain left anywhere in the function;
  rewire   every planted value still reaches its own probe line and no other (check_worlds.check).
A program without a passing edit of a kind goes without it, with the reason recorded.

    python3 -m oracle.harness.func.stage_cuts --functions F --lift L --result functions.json --families edits.json --out <stage>
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import gc
import hashlib
import json
import random
import re
from pathlib import Path

from gen import chain as GC
from gen.counterfactual import _edit_address, _sub_reg
from oracle.harness.func import census as S
from oracle.harness.func import check_worlds as CW
from oracle.harness.func import corpus as C
from oracle.harness.func import stage_edits as E
from oracle.harness.func import stage_func as F
from oracle.harness.pointer.stage_template import HERE as PDIR
from v58.detect.analysis import open_chains

VERSION = "func-cuts@2"             # @2 adds cut_chain; the other kinds are drawn as in @1
SEED = 20261229
CUTS, KEEPS = ("cut_access", "cut_transmit", "cut_chain"), ("rewire_off",)
FIXED = {"rsp", "rbp"}
MAX_TRIES, MAX_CHAIN = 60, 600
NO_EDIT = ("nop", "endbr", "call", "j", "ret")


def families(line: str, inside: bool) -> list[str]:
    """64-bit names of the registers in the line's address (inside) or anywhere in it."""
    s = " ".join(re.findall(r"\(([^()]*)\)", line)) if inside else line
    return sorted({GC.FAMILY[r] for r in re.findall(r"%(\w+)", s) if r in GC.FAMILY} - {"rsp"})


def mentions(line: str, used: list[str]) -> list[str]:
    """The line with one register mention replaced, for every mention and every register in `used`."""
    out = []
    for m in re.finditer(r"%(\w+)", line):
        old = GC.FAMILY.get(m.group(1))
        if old not in (None, *FIXED):
            out += [line[:m.start()] + _sub_reg(m.group(0), old, new) + line[m.end():] for new in used if new != old]
    return out


def candidates(text: list[str], lines: list[int], ia: int, it: int, rng, window=()) -> dict[str, list[tuple[int, str]]]:
    """{kind: [(instruction index, new line)]} in the order they are tried. window: instructions of the mispredicted run."""
    used = sorted({r for l in text if not l.endswith(":") for r in families(l, False)} - FIXED)
    out = {}
    for kind, k in zip(CUTS[:2], (ia, it)):
        l = text[lines[k]]
        c = [(k, _edit_address(l, old, new)) for old in families(l, True) for new in used if new != old]
        out[kind] = rng.sample(c, len(c))
    addr, other = [], []
    for k, i in enumerate(lines):
        l = text[i]
        if k in (ia, it) or l.split()[0].startswith(NO_EDIT):
            continue
        ins = families(l, True)
        addr += [(k, _edit_address(l, old, new)) for old in ins if old not in FIXED for new in used if new != old]
        if not ins:
            ops = GC.split_operands(l.split(None, 1)[1]) if len(l.split(None, 1)) > 1 else []
            if len(ops) == 2 and ops[0].startswith("%") and GC.FAMILY.get(ops[0][1:]) not in (None, *FIXED):
                old = GC.FAMILY[ops[0][1:]]
                other += [(k, l.replace(ops[0], _sub_reg(ops[0], old, new), 1)) for new in used if new != old]
    out["rewire_off"] = rng.sample(addr, len(addr)) + rng.sample(other, len(other))
    chain = [(k, l) for k in window if not text[lines[k]].split()[0].startswith(NO_EDIT) for l in mentions(text[lines[k]], used)]
    out["cut_chain"] = rng.sample(chain, len(chain))
    return {kind: [(k, l) for k, l in v if l != text[lines[k]]][:MAX_CHAIN if kind == "cut_chain" else MAX_TRIES] for kind, v in out.items()}


def variants(i: str, text: list[str], code: bytes, w: dict) -> tuple[dict, dict]:
    pcs, lines = E.pcs_of(code), F.insn_lines(text)
    ops = [x.mnemonic for x in S.MD.disasm(code, 0)]
    vals, probe = [a["value"] for a in w["alphabet"]], {a["line_addr"] // 64 for a in w["alphabet"]}
    m = E.Machine(code)
    path = lambda tr, q: [q.index(e[1]) for e in tr if e[0] == "pc"]
    want = {x: path(m.run(*F._inputs(w, x, vals[0]))[0], pcs) for x in (w["x_train"], w["x_attack"])}

    def why_not(kind, c):
        q = E.pcs_of(c)
        if len(q) != len(pcs) or [x.mnemonic for x in S.MD.disasm(c, 0)] != ops:
            return "other instructions", None
        w2 = {**w, **{f: q[pcs.index(w[f])] for f in ("bound_pc", "access_pc", "transmit_pc", "trained_target")}}
        m.load(c)
        for x, p in want.items():
            a, b = (m.run(*F._inputs(w2, x, v)) for v in (vals[0], vals[-1]))
            if a[1] or b[1]:
                return "faults without speculation", None
            if a[0] != b[0]:
                return "depends on the plant without speculation", None
            if path(a[0], q) != p:
                return "another path without speculation", None
            if {e[1] // 64 for e in a[0] if e[0] == "r"} & probe:
                return "touches a probe line without speculation", None
        if kind in CUTS:
            first = E.forced(m, w2, vals[0])
            if {e[1] // 64 for e in first if e[0] == "r"} & probe or any(E.forced(m, w2, v) != first for v in vals[1:]):
                return "mispredicted run still depends on the plant", None
            if open_chains(c):
                return "the analysis still finds an open chain", None
        elif (e := CW.check(c, w2)) != "ok":
            return e, None
        return F.replay(m, w2), w2

    tr = E.forced(m, w, vals[0])                      # the parent's mispredicted run, bound to transmit
    ib = [n for n, e in enumerate(tr) if e == ("pc", w["bound_pc"])][w["bound_occurrence"] - 1]
    ja = next(n for n in range(ib, len(tr)) if tr[n] == ("pc", w["access_pc"]))
    jt = next(n for n in range(ja, len(tr)) if tr[n] == ("pc", w["transmit_pc"]))
    window = sorted({pcs.index(e[1]) for e in tr[ib + 1:jt + 1] if e[0] == "pc"})
    good, left = {}, {}
    cand = candidates(text, lines, pcs.index(w["access_pc"]), pcs.index(w["transmit_pc"]), random.Random(f"{SEED}:{i}"), window)
    for kind, cs in cand.items():
        why = collections.Counter()
        sub = lambda k, l: text[:lines[k]] + [l] + text[lines[k] + 1:]
        for (k, l), c in zip(cs, C.assemble([sub(k, l) for k, l in cs])):
            if c is None:
                why["does not assemble"] += 1
                continue
            e, w2 = why_not(kind, c[0])
            if not e:
                good[kind] = {"code": c[0], "world": w2, "edit": {"insn": k, "old": text[lines[k]].strip(), "new": l.strip()}}
                break
            why[e] += 1
        else:
            left[kind] = f"no edit passes: {dict(why)}"
    return good, left


def prepare(args) -> dict:
    r, text = args
    gc.collect()
    code = C.assemble([text])[0][0]
    _, p = F.prepare((r, text, code))
    if isinstance(p, str):
        return {"id": r["id"], "left_out": {"parent": p}}
    w, twin = p["world"], C.assemble([p["twin_text"]])[0][0]
    w2 = F.check_twin((code, twin, w))
    if isinstance(w2, str):
        return {"id": r["id"], "left_out": {"twin": w2}}
    good, left = variants(r["id"], text, code, w)
    return {"id": r["id"], "left_out": left, "flush": p["flush"], "shared_line": p["shared_line"],
            "programs": {"body": {"code": code, "world": w}, "twin": {"code": twin, "world": w2}, **good}}


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--lift", "--result", "--families", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--controls", default=str(PDIR / "results/controls_lift.jsonl"))
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    rows = {f["function"]: f for f in json.loads(Path(a.result).read_text())["functions"]}
    par = sorted(f["function"] for f in json.loads(Path(a.families).read_text())["families"] if f["counts"])
    R = {r["id"]: r for r in map(json.loads, open(a.lift)) if r["id"] in par}
    T_ = {r["id"]: r["text"] for r in map(json.loads, open(a.functions)) if r["id"] in par}
    out = Path(a.out)
    meta = F.begin(out, a.controls)
    with cf.ProcessPoolExecutor(a.workers) as ex:
        done = list(ex.map(prepare, [(R[i], T_[i]) for i in par]))
    st, left = collections.Counter(), {}
    for p in done:
        i, f = p["id"], rows[p["id"]]
        left.update({f"{i} {k}": v for k, v in p["left_out"].items()})
        if not any(k in p.get("programs", {}) for k in (*CUTS, *KEEPS)):
            continue
        if (p["programs"]["body"]["world"].get("moved", 0), p["shared_line"]) != (f["moved"], f["shared_line"]):
            raise SystemExit(f"{i}: the parent's world is not the first run's")
        for kind, x in p["programs"].items():
            meta["jobs"].append(F.write(out, f"func_v1/{i}/{kind}", x["code"], x["world"], p["flush"], {
                "role": None, "part": "D", "function_id": i, "variant": kind, "offset": f["moved"],
                "predicted": "leak" if kind == "body" or kind in KEEPS else "safe", "edit": x.get("edit"), "shared_line": p["shared_line"],
                **{k: f[k] for k in ("distinct", "package", "opt", "bound_from", "x_in", "use", "window_insns", "calls")}}))
            st[kind] += 1
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    meta.update(front_end="func_v1", stage_version=VERSION, left_out=left,
                inputs={"functions": sha(a.functions), "lift": sha(a.lift), "result": sha(a.result),
                        "families": sha(a.families), "func.c": sha(F.HERE / "func.c")})
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    print(f"{len(meta['jobs'])} jobs from {len(par)} programs; jobs.json sha256 {sha(out / 'jobs.json')}")
    print(dict(st))
    for k, v in collections.Counter((k.split()[-1], v[:150]) for k, v in left.items()).most_common(12):
        print("  left out", v, k)


if __name__ == "__main__":
    main()
