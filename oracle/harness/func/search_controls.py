#!/usr/bin/env python3
"""Controls of the independent search (prereg 2026-12-29, second, item 4): known leaks, planted leaks, harmless versions.

    python3 -m oracle.harness.func.search_controls build dev|test DIR     # DIR/controls_<half>.jsonl
    python3 -m oracle.harness.func.search --functions ... --out ...
    python3 -m oracle.harness.func.search_controls score DIR/controls_<half>.jsonl DIR/w_controls_<half>.jsonl

Planted: one textbook chain in a chain-free function of a v59 training package, at a random place:
  call      after a call, where the census has stopped;   equality   behind an equality jump;
  ordinary  before any call, behind a relational jump, where the census must see it.
The chain reads its own global object, saves registers and flags and steps over the red zone.
Functions with a call that never returns (exit, abort, assert) are not used: they have no normal end in the harness.
Harmless: every known leaking function with a fence on both sides of every conditional jump (no witness at all may
be found); its hardware-verified cuts (none either). Its twins hold one fence, so a leak through another jump can
remain: a witness there is a candidate for the i5, not an error.
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys
from pathlib import Path

from oracle.harness.func import census as S
from oracle.harness.func import corpus as C
from oracle.harness.func import search as SE

SEED, EACH = 20261229, 40
JCC = lambda l: l.split()[0][0] == "j" and not l.split()[0].startswith("jmp")
isl = lambda l: l.endswith(":")
# calls that never come back: the stub returns from them, so the function has no normal end in the harness
NORETURN = re.compile(r"\b(__assert\w*|_?_?exit|_Exit|abort|x?longjmp|siglongjmp|\w*fatal\w*|errx?|verrx?|usage|\w*die\w*|\w*panic\w*|__stack_chk_fail)\b(@PLT)?$")
SAVE = ["leaq\t-128(%rsp), %rsp", "pushfq", "pushq\t%rax", "pushq\t%rcx", "pushq\t%rdx"]
LOAD = ["movq\tplant_obj(%rip), %rax", "movq\tplant_idx(%rip), %rcx"]
USE = ["movq\t64(%rax), %rdx", "movq\t(%rdx,%rcx,8), %rdx", "movq\t(%rdx), %rdx"]
BACK = ["popq\t%rdx", "popq\t%rcx", "popq\t%rax", "popfq", "leaq\t128(%rsp), %rsp"]
CHECK = {"relational": ["cmpq\t(%rax), %rcx", "jae\t.Lplant"],
         "equal": ["cmpq\t(%rax), %rcx", "jne\t.Lplant"],
         "valid flag": ["movq\t8(%rax), %rdx", "cmpl\t$1, (%rdx,%rcx,4)", "jne\t.Lplant"]}


def plant(t: list[str], at: int, check: str) -> list[str]:
    ins = ["\t" + l for l in SAVE + LOAD + CHECK[check] + USE] + [".Lplant:"] + ["\t" + l for l in BACK]
    return t[:at] + ins + t[at:]


def places(t: list[str], kind: str) -> list[int]:
    """Line numbers before which the chain may go. The census walks up to the first call of each path; `ordinary`
    is limited to the straight code in front of the first jump or call, so that it is certainly walked."""
    ins = [i for i, l in enumerate(t) if not isl(l)]
    end = next((i for i in ins if t[i].split()[0].startswith(("ret", "j", "call"))), ins[-1])
    if kind == "call":
        body = t.index(".Lout_ret:") if ".Lout_ret:" in t else len(t)
        return [i + 1 for i in ins if t[i].split()[0].startswith("call") and i < body]
    if kind == "ordinary":
        return [i for i in ins if i <= end]
    return [i for i in ins if i <= end or not t[i].split()[0].startswith("ret") and i < (t.index(".Lout_ret:") if ".Lout_ret:" in t else len(t))]


def planted(half: str) -> list[dict]:
    from v58.build import load
    from v59 import build as B
    split = json.loads(B.SPLITS[0].read_text())["half"]
    tx = {r["id"]: r["text"] for r in load(B.FUNC[0] / "functions.jsonl") if split.get(r["package"]) == "train"}
    cs = [r for r in load(B.FUNC[0] / "census.jsonl") if split.get(r["package"]) == "train"]
    bad = {(r["package"], r["function"]) for r in cs if r["status"] != "ok" or r["chains"] or r["truncated"]}
    ids = sorted(r["id"] for r in cs if (r["package"], r["function"]) not in bad and not any(NORETURN.search(e) for e in r["edits"]))
    rng = random.Random(f"{SEED}:plant")
    rng.shuffle(ids)
    out, used, n = [], set(), collections.Counter()
    for kind in ("call", "equality", "ordinary"):
        for i in ids:
            if n[kind] == EACH:
                break
            fn = tuple(i.split(":")[:2])
            ps = places(tx[i], kind)
            if fn in used or not ps:
                continue
            check = "relational" if kind != "equality" else ("equal", "valid flag")[n[kind] // 2 % 2]
            t = plant(tx[i], rng.choice(ps), check)
            code = C.assemble([t])[0]
            if code is None:
                continue
            ch, _ = S.chains(code[0])
            if bool(ch) != (kind == "ordinary"):
                continue                               # the census must see the ordinary ones and miss the others
            used.add(fn)
            out.append({"id": f"planted/{kind}/{i}", "group": f"planted {kind}", "check": check,
                        "half": ("dev", "test")[n[kind] % 2], "text": t})
            n[kind] += 1
    return [r for r in out if r["half"] == half]


def fence_all(t: list[str]) -> list[str]:
    """A fence after every conditional jump and at every label."""
    out = []
    for l in t:
        out.append(l)
        if isl(l) or JCC(l):
            out.append("\tlfence")
    return out


def known(half: str) -> list[dict]:
    from v58.build import FUNCS, load
    from v59 import build as B
    from v59.detect import final as F
    if half == "test":
        fs, runs = B.real_functions("test"), F.TEST_RUNS
    else:
        ids = {p["leak_id"].rsplit("/", 1)[0] for f in ("real_function_pairs.jsonl", "real_function_pairs_early.jsonl") for p in load(FUNCS / f)}
        fs = {r["id"]: r for r in load(FUNCS / "functions.jsonl") if r["id"] in ids} | B.real_functions("train")
        runs = B.REAL_RUNS
    rows = []
    for i, f in sorted(fs.items()):
        rows += [{"id": f"known/{i}", "group": "known leak", "text": f["text"]},
                 {"id": f"fenced/{i}", "group": "fenced everywhere", "text": fence_all(f["text"])}]
    for r in B.labelled(runs, {i: f["text"] for i, f in fs.items()}):
        if r["kind"] == "twin" or r["kind"] in B.CUTS:
            rows.append({"id": f"{r['kind']}/{r['function_id']}", "group": "verified " + ("twin" if r["kind"] == "twin" else "cut"),
                         "kind": r["kind"], "text": r["raw"]})
    return rows


PASS = {"known leak": 0.8, "planted call": 0.6, "planted equality": 0.6, "planted ordinary": 0.6}
NONE = ("fenced everywhere", "verified cut")


def score(rows: list[dict], res: dict[str, dict]) -> dict:
    g = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        w = res[r["id"]].get("worlds", [])
        k = r["group"]
        g[k]["programs"] += 1
        g[k]["witness"] += bool(w)
        g[k]["witness, jump waits for memory"] += any(x["flush"] for x in w)
    return {k: dict(v) for k, v in g.items()}


def main(argv):
    if argv[0] == "build":
        half, d = argv[1], Path(argv[2])
        rows = known(half) + planted(half)
        (d / f"controls_{half}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(collections.Counter(r["group"] for r in rows))
    else:
        rows = [json.loads(l) for l in open(argv[1])]
        for k, v in score(rows, {r["id"]: r for r in map(json.loads, open(argv[2]))}).items():
            n, w = v["programs"], v["witness"]
            ok = w >= PASS[k] * n if k in PASS else not w if k in NONE else None
            print(f"{k}: {w} of {n} have a witness, {v['witness, jump waits for memory']} with a jump that waits for memory"
                  + ("" if ok is None else "  -> met" if ok else "  -> MISSED"))


if __name__ == "__main__":
    main(sys.argv[1:])
