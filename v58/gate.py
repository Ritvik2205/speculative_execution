#!/usr/bin/env python3
"""The pre-training gate of v58/SPEC.md. No detector is trained: rules see one feature of the text each.

    python3 -m v58.gate             # writes v58/REPORT.md, exit code 1 if an item fails
"""
from __future__ import annotations

import collections
import concurrent.futures as cf
import json
import sys

import numpy as np
from sklearn.tree import DecisionTreeClassifier

from v57 import neardup
from v58 import text
from v58.build import HELD_PACKAGES, OUT, ROOT, load, real_tests, twins_of

MAX_STRATUM, MAX_POOLED, MIN_FENCE_RATIO, MAX_TWINS = 0.65, 0.75, 0.5, 0.01


def ops(r) -> list[str]:
    return [l.strip().split("\t")[0].split()[-1] for l in r["text"] if not l.endswith(":")]


def numeric(r) -> dict[str, float]:
    o = ops(r)
    at = [i / max(1, len(o) - 1) for i, x in enumerate(o) if "fence" in x]
    return {"length": len(o), "labels": sum(l.endswith(":") for l in r["text"]), "jumps": sum(x[0] == "j" for x in o),
            "loads and stores": sum("(" in l and not l.strip().startswith("lea") for l in r["text"]),
            "fence present": bool(at), "number of fences": len(at),
            "first fence position": at[0] if at else -1.0, "last fence position": at[-1] if at else -1.0}


def bal(pred, gold) -> float:
    pred, gold = np.asarray(pred), np.asarray(gold)
    return float(np.mean([(pred[gold == c] == c).mean() for c in (0, 1)]))


def rules(train: list[dict], test: list[dict]) -> dict[str, float]:
    """Balanced accuracy on test of each one-feature rule fitted on train."""
    y, z = ([int(r["label"] == "LEAK") for r in s] for s in (train, test))
    if len(set(y)) < 2 or len(set(z)) < 2:
        return {}
    a, b = [numeric(r) for r in train], [numeric(r) for r in test]
    out = {}
    for k in a[0]:
        m = DecisionTreeClassifier(max_depth=2, class_weight="balanced", min_samples_leaf=5, random_state=0)
        m.fit([[r[k]] for r in a], y)
        out[k] = bal(m.predict([[r[k]] for r in b]), z)
    # the opcode is chosen on train; its score is the test score
    A, B = [set(ops(r)) for r in train], [set(ops(r)) for r in test]
    y_ = np.array(y)
    best = max(sorted(set().union(*A)), key=lambda o: abs(bal([o in s for s in A], y_) - 0.5))
    sign = bal([best in s for s in A], y_) >= 0.5
    out[f"best opcode ({best})"] = bal([(best in s) == sign for s in B], z)
    return out


def assembles(rows: list[list[str]]) -> int:
    """How many rows do not assemble as stored."""
    return sum(t is None for t in text.normalise(rows))


def check(train, test, mix) -> tuple[list[tuple[str, bool, str]], dict]:
    items, tables = [], {}
    every = train + test + mix
    with cf.ThreadPoolExecutor(5) as ex:
        bad = sum(ex.map(assembles, [[r["text"] for r in every[i:i + 500]] for i in range(0, len(every), 500)]))
    lost = sum(bool(text.unresolved(r["text"])) for r in every)
    items.append(("1 assembles, jump targets present", not bad and not lost, f"{bad} do not assemble, {lost} with a lost target, of {len(every)}"))

    shared = {r["cluster"] for r in train} & {r["cluster"] for r in test}
    held = sum(r.get("package") in HELD_PACKAGES for r in train + test)
    rate = {}
    for st in ("template", "revizor", "authored", "compiled"):
        te = [r for r in test if r["stratum"] == st]
        rate[st] = len(twins_of(te, [r for r in train if r["stratum"] == st])) / max(1, len(te))
    real = real_tests()
    near_real = len(twins_of(train, real))
    locked = {tuple(neardup_ops(r["sequence"])) for r in load(ROOT / "v54/data/v54_test.jsonl")}
    in_locked = sum(tuple(neardup_ops(r["text"])) in locked for r in train)
    items.append(("2 nothing crosses the split",
                  not shared and not held and not in_locked and max(rate.values()) <= MAX_TWINS and not near_real,
                  f"shared clusters {len(shared)}; rows of held packages {held}; test rows with a near-duplicate in train: "
                  + ", ".join(f"{k} {v:.1%}" for k, v in rate.items())
                  + f"; train rows near a real-function test row {near_real}; train rows in the locked v54 test {in_locked}"))

    lab = collections.defaultdict(set)
    for r in train + test:
        lab["\n".join(r["text"])].add(r["label"])
    n = sum(len(v) > 1 for v in lab.values())
    items.append(("3 no conflicting labels", n == 0, f"{n} texts"))

    parts = {"template core": lambda r: r["stratum"] == "template" and r.get("core"),
             "revizor core": lambda r: r["stratum"] == "revizor" and r.get("core"),
             "authored core": lambda r: r["stratum"] == "authored" and r.get("core"),
             "template all": lambda r: r["stratum"] == "template", "revizor all": lambda r: r["stratum"] == "revizor",
             "authored all": lambda r: r["stratum"] == "authored",
             "pooled": lambda r: r["stratum"] == "compiled" or r.get("core")}
    for name, f in parts.items():
        tr, te = [r for r in train if f(r)], [r for r in test if f(r)]
        t = tables[name] = rules(tr, te)
        if not t:                                       # no rows of one label on one side
            del tables[name]
            items.append((f"4 single features, {name}", False, f"cannot be scored: {len(tr)} train, {len(te)} test rows"))
            continue
        lim = MAX_POOLED if name == "pooled" else MAX_STRATUM
        pos = {k: v for k, v in t.items() if "position" in k}
        oth = {k: v for k, v in t.items() if "position" not in k}
        groups = [("6 pooled", t)] if name == "pooled" else [("4 single features", oth), ("5 fence position", pos)]
        for item, g in groups:
            k = max(g, key=g.get)
            items.append((f"{item}, {name}", g[k] <= lim, f"worst: {k} {g[k]:.3f} (limit {lim}; {len(tr)} train, {len(te)} test rows)"))
        if name != "pooled":
            sh = {l: np.mean([numeric(r)["fence present"] for r in tr + te if r["label"] == l]) for l in ("LEAK", "SAFE")}
            items.append((f"7 fences on both sides, {name}", sh["LEAK"] >= MIN_FENCE_RATIO * sh["SAFE"],
                          f"LEAK {sh['LEAK']:.0%}, SAFE {sh['SAFE']:.0%}"))
    return items, tables


def neardup_ops(seq) -> list[str]:
    """Mnemonics in order, without operand-size suffix, so older rows compare."""
    return [l.split()[0].rstrip("qlwb") for l in seq if l.strip() and not l.strip().endswith(":") and not l.strip().startswith(".")]


def main() -> int:
    S = {s: load(OUT / f"{s}.jsonl") for s in ("train", "test", "test_mix")}
    items, tables = check(S["train"], S["test"], S["test_mix"])
    man = json.loads((ROOT / "v58/manifest.json").read_text())
    L = ["# v58: what was built, and the gate", "", "Generated by `python3 -m v58.gate`. Thresholds: `v58/SPEC.md`.", "",
         "| gate item | result | detail |", "|---|---|---|"]
    L += [f"| {n} | {'pass' if ok else '**FAIL**'} | {d} |" for n, ok, d in items]
    L += ["", "## Rows", "", "| set | stratum | label | rows | clusters | lengths (10th, median, 90th) | with a fence |", "|---|---|---|---|---|---|---|"]
    for s, rs in S.items():
        g = collections.defaultdict(list)
        for r in rs:
            g[r["stratum"], r["label"]].append(r)
        for (st, lab), q in sorted(g.items()):
            n = [len(ops(r)) for r in q]
            L.append(f"| {s} | {st} | {lab} | {len(q)} | {len({r['cluster'] for r in q})} | "
                     f"{', '.join(str(int(x)) for x in np.percentile(n, [10, 50, 90]))} | "
                     f"{np.mean([numeric(r)['fence present'] for r in q]):.0%} |")
    L += ["", "## One-feature rules, balanced accuracy on test", "", "| part | " + " | ".join(k if "opcode" not in k else "best opcode" for k in tables["pooled"]) + " |",
          "|---|" + "---|" * len(tables["pooled"])]
    L += [f"| {p} | " + " | ".join(f"{v:.3f}" + (f" {k[12:]}" if "opcode" in k else "") for k, v in t.items()) + " |" for p, t in tables.items()]
    L += ["", "## Kinds", ""] + [f"- {s}: " + "; ".join(f"{k.strip()} {v}" for k, v in c.items()) for s, c in man["counts"].items()]
    L += ["", "Dropped while building: " + "; ".join(f"{k} {v}" for k, v in man["dropped"].items()) + ".", "",
          "Files (not committed): " + "; ".join(f"{k} sha256 `{v['sha256']}`" for k, v in man["files"].items()) + "."]
    (ROOT / "v58/REPORT.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[4:]))
    return int(not all(ok for _, ok, _ in items))


if __name__ == "__main__":
    sys.exit(main())
