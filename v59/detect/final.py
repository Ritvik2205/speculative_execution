#!/usr/bin/env python3
"""Development checks, freeze and final test of v59 (prereg "2026-12-28 (second)", items 7, 8 and 17).

    python3 -m v59.detect.final dev       # item 7 from the fetched runs -> v59/detect/DEV.md, dev.json
    python3 -m v59.detect.final freeze    # only if item 7 is met: hashes -> v59/detect/freeze.json
    python3 -m v59.detect.final items     # only after the freeze: the final test's texts
    bash v59/detect/submit_final.sh       # both graph models score them on the cluster
    python3 -m v59.detect.final score     # once: v59/detect/RESULTS.md, results.json
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
import re
import sys

import numpy as np

from v58 import scan, text
from v58.build import load
from v58.detect import report as R
from v59 import build as B
from v59.detect import data as D

HERE, RUNS = B.ROOT / "v59/detect", B.ROOT / "eval/cluster_out"
NEW, OLD, RIVAL = "graph, v59 (primary)", "graph, v58 (before)", "shortcut model"
TEST_RUNS = [(B.RES / f"func_v59{x}", f) for x, f in (
    ("", "functions.json"), ("_late", "edits.json"), ("_early", "edits.json"), ("_cuts", "cuts.json"), ("_cuts2", "cuts.json"),
    ("b", "functions.json"), ("b_late", "edits.json"), ("b_early", "edits.json"), ("b_cuts", "cuts.json"))]
PROTECT = ("fence_pre", "fence_mid", "twin")
VIEWS = {"late": ("fence_post", "fence_else"), "early": ("fence_load", "fence_entry")}
MAX_MIX = 200                                  # chain-free functions per package
MAX_FENCE, MIN_ORDER, SHARE = 0.10, 0.80, 0.01
CODE = ["v59/detect/final.py", "v59/detect/data.py", "v59/detect/submit.sh", "v59/detect/submit_final.sh", "v59/build.py",
        "v59/manifest.json", *R.CODE]


# ------------------------------------------------------------------ item 7
def dev() -> int:
    P = load(B.OUT / "probes.jsonl")
    S = [R.scores(RUNS / f"v59_graph_s{s}/scores_items_dev.jsonl") for s in D.SEEDS]
    fence = collections.defaultdict(list)
    for x in P:
        if x["probe"] == "A":
            fence[x["src"], x["kind"]].append(x["id"])
    flagged = {" / ".join(k): float(np.mean([[s[i] > 0.5 for i in v] for s in S])) for k, v in fence.items()}
    by, fn = collections.defaultdict(lambda: collections.defaultdict(list)), {}
    for x in P:
        if x["probe"] == "B":
            by[x["base"]][re.sub(r"\d", "", x["kind"])].append(x["id"])
            fn[x["base"]] = x["cluster"]
    order = {}
    for k in ("control", "body"):
        per = collections.defaultdict(list)
        for b, v in by.items():
            per[fn[b]].append(np.mean([[s[i] > s[j] for i in v[k] for j in v["cut"]] for s in S]))
        order[k] = float(np.mean([np.mean(v) for v in per.values()]))
    worst = max(v for k, v in flagged.items() if not k.endswith("plain"))
    res = {"flagged": flagged, "worst useless fence": worst, "intact above cut": order["control"], "as is above cut": order["body"],
           "met": bool(worst <= MAX_FENCE and order["control"] >= MIN_ORDER)}
    (HERE / "dev.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# v59: development checks (item 7)", "", "Probes of ticket 69 on the v58 test part, ten seeds. No claim is made from them.", "",
         f"**{'Met' if res['met'] else 'Missed'}.** Worst useless fence {worst:.1%} (limit {MAX_FENCE:.0%}, v58: 65%). Intact edit above cut "
         f"{order['control']:.3f} (at least {MIN_ORDER}, v58: 0.674), over {len(set(fn.values()))} functions; the function as is above its cut {order['body']:.3f} (v58: 0.726).", "",
         "| chain-free compiled functions | flagged |", "|---|---|"] + [f"| {k} | {v:.1%} |" for k, v in flagged.items()]
    (HERE / "DEV.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


# ------------------------------------------------------------------ freeze
def state() -> dict:
    ck = {f"v59_graph_s{s}": (RUNS / f"v59_graph_s{s}/checkpoint.sha256").read_text().split()[0] for s in D.SEEDS}
    v58 = json.loads((B.ROOT / "v58/detect/freeze.json").read_text())["checkpoints"]
    ck |= {f"v58_graph_s{s}": v58[f"graph_s{s}"] for s in D.SEEDS}
    files = sorted([*D.DIR.glob("*_s?.jsonl"), D.DIR / "items_dev.jsonl"])
    return {"checkpoints": ck, "data": {f.name: R.sha(f) for f in files}, "code": {c: R.sha(B.ROOT / c) for c in CODE}}


def frozen() -> None:
    f = HERE / "freeze.json"
    if not f.exists() or json.loads(f.read_text()) != state():
        raise SystemExit("not frozen, or models, data or code are not the frozen ones")


# ------------------------------------------------------------------ the final test's texts
def family_items() -> list[dict]:
    """Every labelled program of the leaking functions of the test half."""
    fs = B.real_functions("test")
    group = {k: v for p in B.SPLITS for k, v in json.loads(p.read_text())["group"].items()}
    rows = B.labelled(TEST_RUNS, {i: f["text"] for i, f in fs.items()})
    tx = text.normalise([r["raw"] for r in rows])
    if None in tx:
        raise SystemExit("a test program does not assemble")
    return [{"id": f"{r['function_id']}/{r['kind']}", "function": r["function_id"], "kind": r["kind"], "gold": r["label"],
             "group": group[r["function_id"]], "package": fs[r["function_id"]]["package"], "sequence": t} for r, t in zip(rows, tx)]


def mix_items(leaks: set[str], train: set[str]) -> list[dict]:
    """Chain-free functions of the packages of the test half, one build each, at most MAX_MIX per package."""
    half = json.loads(B.SPLITS[0].read_text())["half"]
    out = []
    for folder, ok in zip(B.FUNC, (lambda p: half.get(p) == "test", lambda p: True)):
        tx = {r["id"]: r["text"] for r in load(folder / "functions.jsonl") if ok(r["package"])}
        cs = [r for r in load(folder / "census.jsonl") if ok(r["package"])]
        bad = {(r["package"], r["function"]) for r in cs if r["status"] != "ok" or r["chains"] or r["truncated"]}
        by = collections.defaultdict(dict)
        for r in sorted(cs, key=lambda r: r["id"]):
            if (r["package"], r["function"]) not in bad and r["id"] in tx:
                f = scan.feats(tx[r["id"]])
                if not f["timer"] and not f["flush"]:
                    by[r["package"]].setdefault(r["function"], r["id"])
        for p in sorted(by):
            ids = sorted(by[p].values())
            out += [(p, i, tx[i]) for i in random.Random(f"{B.SEED}:mix:{p}").sample(ids, min(MAX_MIX, len(ids)))]
    rows, seen = [], set(train) | leaks
    for (p, i, _), t in zip(out, text.normalise([t for _, _, t in out])):
        k = "\n".join(t or [])
        if k and k not in seen:
            seen.add(k)
            rows.append({"id": f"mix/{i}", "package": p, "sequence": t})
    return rows


def items() -> int:
    frozen()
    fam = family_items()
    train = {"\n".join(r["sequence"]) for s in D.SEEDS for r in load(D.DIR / f"train_s{s}.jsonl")}
    mix = mix_items({"\n".join(r["sequence"]) for r in fam}, train)
    D.write("final_families.jsonl", fam)
    D.write("final_mix.jsonl", mix)
    D.write("items_final.jsonl", [{"id": r["id"], "sequence": r["sequence"], "arch": "x86_64", "label": "SAFE"} for r in fam + mix])  # placeholder label
    print(len({r["function"] for r in fam}), "functions,", len({r["group"] for r in fam}), "groups,", len({r["package"] for r in mix}), "packages in the mix")
    return 0


# ------------------------------------------------------------------ scoring
def comparisons(fam: list[dict]) -> dict[str, list[tuple[str, str, str]]]:
    """{view: [(function, leaking id, safe id)]}."""
    by = collections.defaultdict(dict)
    for r in fam:
        by[r["function"]][r["kind"]] = r
    out = collections.defaultdict(list)
    for f, v in sorted(by.items()):
        for view, a, b in [("chain", "body", c) for c in B.CUTS] + [("intact edit", "rewire_off", c) for c in B.CUTS] + \
                          [(w, a, b) for w, ls in VIEWS.items() for a in ls for b in PROTECT] + [("mask", "mask_reg", "mask_ok")]:
            if a in v and b in v and v[a]["gold"] == "LEAK" and v[b]["gold"] == "SAFE":
                out[view].append((f, v[a]["id"], v[b]["id"]))
    return dict(out)


def found(scores: list[dict], pos: list[str], neg: list[str]) -> np.ndarray:
    """Per leaking function, the share of seeds that find it when at most SHARE of the others is flagged."""
    out = []
    for s in scores:
        cut = np.sort([s[i] for i in neg])[::-1][int(SHARE * len(neg))]
        out.append([s[i] > cut for i in pos])
    return np.mean(out, 0)


def evaluate(dets: dict[str, list[dict]], fam: list[dict], mix: list[dict]) -> dict:
    """Items 8a to 8c. A function counts once per view; intervals resample groups, the same draw for every detector."""
    group = {r["function"]: r["group"] for r in fam}
    clusters = sorted(set(group.values()))
    W = R.resamples(clusters)
    res, boot = {"groups": len(clusters), "functions": len(group), "packages": len({r["package"] for r in fam}), "mix": len(mix), "views": {}}, {}
    for view, cs in comparisons(fam).items():
        fs = sorted({f for f, _, _ in cs})
        res["views"][view] = {"pairs": len(cs), "functions": len(fs), "groups": len({group[f] for f in fs})}
        for n, ss in dets.items():
            per = collections.defaultdict(list)
            for f, a, b in cs:
                per[f].append(np.mean([R.outcome(s[a], s[b]) for s in ss]))
            v = [float(np.mean(per[f])) for f in fs]
            boot[view, n] = R.boot_acc(v, [group[f] for f in fs], clusters, W)
            res["views"][view][n] = {"acc": float(np.mean(v)), "ci": R.ci(boot[view, n])}
            if view == "chain" and n == NEW:
                res["chain by function"] = dict(zip(fs, v))
    body = sorted((r for r in fam if r["kind"] == "body"), key=lambda r: r["function"])
    neg = [r["id"] for r in mix]
    res["found"] = {}
    for n, ss in dets.items():
        v = found(ss, [r["id"] for r in body], neg)
        boot["found", n] = R.boot_acc(list(v), [r["group"] for r in body], clusters, W)
        res["found"][n] = {"share": float(v.mean()), "ci": R.ci(boot["found", n]), "count": float(v.sum()),
                           "auroc": float(np.mean([R.auroc([s[r["id"]] for r in body], [s[i] for i in neg]) for s in ss]))}
        if n == NEW:
            res["found by function"] = {r["function"]: float(x) for r, x in zip(body, v)}
    V = res["views"]
    da, db = R.ci(boot["chain", NEW] - boot["chain", RIVAL]), R.ci(boot["found", NEW] - boot["found", OLD])
    c = {"large enough": res["groups"] >= 12 and res["packages"] >= 4,
         "a": V["chain"][NEW]["ci"][0] > 0.5 and da[0] > 0, "a difference ci": da,
         "b": db[0] > 0, "b difference": res["found"][NEW]["share"] - res["found"][OLD]["share"], "b difference ci": db,
         "c": V["late"][NEW]["ci"][0] > 0.5 and V["early"][NEW]["ci"][0] > 0.5}
    res["conditions"] = {**c, "all": bool(c["large enough"] and c["a"] and c["b"] and c["c"])}
    return res


def without(package: str, fam):
    return [r for r in fam if r["package"] != package]


def score() -> int:
    from v58.detect import analysis, baselines
    frozen()
    fam, mix = load(D.DIR / "final_families.jsonl"), load(D.DIR / "final_mix.jsonl")
    every = fam + mix
    dets = {NEW: [], OLD: []}
    for s in D.SEEDS:
        for n, v in ((NEW, "v59"), (OLD, "v58")):
            dets[n].append(R.scores(RUNS / f"v59_final_s{s}/scores_{v}.jsonl"))
    if any(set(x) != {r["id"] for r in every} for ss in dets.values() for x in ss):
        raise SystemExit("a score file does not match the items")
    for n in baselines.FEATURES:
        dets[n] = []
        for s in D.SEEDS:
            f = baselines.fit(n, load(D.DIR / f"train_s{s}.jsonl"), s)
            dets[n].append(dict(zip([r["id"] for r in every], map(float, f([r["sequence"] for r in every])))))
    dets["program analysis"] = [{r["id"]: -1 if c is None else c for r, c in zip(every, analysis.scores([r["sequence"] for r in every]))}]
    res = {"all": evaluate(dets, fam, mix), "without isl": evaluate(dets, without("isl", fam), mix)}
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    (HERE / "RESULTS.md").write_text(render(res))
    print(render(res))
    return 0


def render(res) -> str:
    L = ["# v59: final test", "", "Generated by `python3 -m v59.detect.final score`. Rules: prereg \"2026-12-28 (second)\", items 8, 9 and 17. "
         "Mean over 10 seeds, 95% intervals from resampled groups.", ""]
    yn, f = lambda b: "yes" if b else "no", lambda r, k="acc": f"{r[k]:.3f} [{r['ci'][0]:.3f}, {r['ci'][1]:.3f}]"
    for name, r in res.items():
        c = r["conditions"]
        L += [f"## {name[0].upper() + name[1:]}: {r['functions']} leaking functions, {r['groups']} groups, {r['packages']} packages", ""]
        if name == "all":
            L += [f"**The primary model {'passes' if c['all'] else 'does not pass'}.**", ""]
        L += [f"- 8a chain: {yn(c['a'])} (difference to the shortcut model, interval {c['a difference ci'][0]:+.3f} to {c['a difference ci'][1]:+.3f})",
              f"- 8b finding leaks: {yn(c['b'])} (difference to v58 {c['b difference']:+.3f}, interval {c['b difference ci'][0]:+.3f} to {c['b difference ci'][1]:+.3f})",
              f"- 8c fence views: {yn(c['c'])}", ""]
        ds = list(r["found"])
        L += ["| comparison | functions / groups | " + " | ".join(ds) + " |", "|---|---|" + "---|" * len(ds)]
        L += [f"| {v} | {x['functions']} / {x['groups']} | " + " | ".join(f(x[d]) for d in ds) + " |" for v, x in r["views"].items()]
        L += [f"| found at 1% flagged, share | {r['functions']} / {r['groups']} | " + " | ".join(f(r["found"][d], "share") for d in ds) + " |",
              f"| found at 1% flagged, functions | among {r['mix']} without a chain | " + " | ".join(f"{r['found'][d]['count']:.1f}" for d in ds) + " |",
              "| AUROC in the mix | | " + " | ".join(f"{r['found'][d]['auroc']:.3f}" for d in ds) + " |", ""]
    a = res["all"]
    L += ["Program analysis is right by construction on cuts and in the mix: cuts were kept only if it finds no chain left, and the others of the mix were chosen by the same census.", "",
          "## By function, primary model", "", "| function | above its cut | found at 1% (share of seeds) |", "|---|---|---|"]
    L += [f"| {k} | {a['chain by function'][k]:.2f} | {v:.1f} |" if k in a["chain by function"] else f"| {k} | no cut | {v:.1f} |" for k, v in a["found by function"].items()]
    return "\n".join(L) + "\n"


def freeze() -> int:
    if not json.loads((HERE / "dev.json").read_text())["met"]:
        raise SystemExit("item 7 is missed: the final test is not run")
    (HERE / "freeze.json").write_text(json.dumps(state(), indent=1) + "\n")
    print("frozen")
    return 0


if __name__ == "__main__":
    sys.exit({"dev": dev, "freeze": freeze, "items": items, "score": score}[sys.argv[1]]())
