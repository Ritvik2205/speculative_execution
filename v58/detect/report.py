#!/usr/bin/env python3
"""Freeze and score the detectors of prereg "2026-12-28: training on v58 and the test on real functions".

    python3 -m v58.detect.report freeze    # hashes of all checkpoints, data files and code -> v58/detect/freeze.json
    python3 -m v58.detect.report score     # after the freeze: v58/detect/RESULTS.md and results.json

Graph scores come from eval/cluster_out/v58_<arm>_s<seed>/scores_{val,v58,real}.jsonl (submit.sh).
Pair accuracy: a tie counts half; mean over seeds; 95% interval from 10,000 resamples of whole clusters
(functions), the same resample for both views and for both detectors of a difference.
"""
from __future__ import annotations

import collections
import hashlib
import json
import sys

import numpy as np

from v58.build import ROOT, load
from v58.detect import data as D

RUNS = ROOT / "eval/cluster_out"
HERE = ROOT / "v58/detect"
ARMS = {"graph": "graph (primary)", "nojump": "graph, no jumps", "pairs": "graph, pairs"}
PRIMARY, RIVAL = ARMS["graph"], "shortcut model"
CODE = ["v58/detect/data.py", "v58/detect/baselines.py", "v58/detect/analysis.py", "v58/detect/score_gine.py",
        "v58/detect/report.py", "v58/detect/submit.sh", "v54/train_gine_v38.py", "v54/gine_classifier_v38.py", "v54/pdg_builder.py",
        "v54/inline_features.py", "spec/spec_pdg_builder.py", "spec/x86_64.json", "spec/base.json"]
N_BOOT = 10_000


def sha(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def state() -> dict:
    ck = {}
    for a in ARMS:
        for s in D.SEEDS:
            f = RUNS / f"v58_{a}_s{s}/checkpoint.sha256"
            if not f.exists():
                raise SystemExit(f"{f.relative_to(ROOT)} is missing: not every model is trained")
            ck[f"{a}_s{s}"] = f.read_text().split()[0]
    files = sorted([*D.DIR.glob("*_s?.jsonl"), D.DIR / "items_v58.jsonl"])
    return {"checkpoints": ck, "data": {f.name: sha(f) for f in files}, "code": {c: sha(ROOT / c) for c in CODE}}


def scores(path) -> dict[str, float]:
    return {r["id"]: r["score"] for r in load(path)}


def outcome(a, b) -> float:
    return 1.0 if a > b else 0.5 if a == b else 0.0


def threshold(val: list[tuple[float, bool]]) -> float:
    """Cut with the best balanced accuracy on validation; a score at or above it is an alarm. Lowest such cut wins."""
    s, y = np.array([v for v, _ in val]), np.array([l for _, l in val])
    cuts = np.unique(s)
    bal = [((s[y] >= c).mean() + (s[~y] < c).mean()) / 2 for c in cuts]
    return float(cuts[int(np.argmax(bal))])


def auroc(pos, neg) -> float:
    pos, neg = np.asarray(pos, float), np.sort(np.asarray(neg, float))
    lo, hi = np.searchsorted(neg, pos, "left"), np.searchsorted(neg, pos, "right")
    return float((lo + hi).mean() / (2 * len(neg)))


def resamples(clusters: list[str], seed: int = 20261228) -> np.ndarray:
    """How often each cluster is drawn, one row per resample."""
    return np.random.default_rng(seed).multinomial(len(clusters), np.ones(len(clusters)) / len(clusters), N_BOOT)


def boot_acc(values: list[float], base: list[str], clusters: list[str], W: np.ndarray) -> np.ndarray:
    at = {c: i for i, c in enumerate(clusters)}
    tot, n = np.zeros(len(clusters)), np.zeros(len(clusters))
    for v, b in zip(values, base):
        tot[at[b]] += v
        n[at[b]] += 1
    d = W @ n
    return np.where(d > 0, (W @ tot) / np.where(d > 0, d, 1), np.nan)


def ci(b) -> list[float]:
    return [float(x) for x in np.nanpercentile(b, [2.5, 97.5])]


def pair_values(det, pairs, key) -> list[float]:
    """Mean over seeds of the outcome of each pair."""
    return [float(np.mean([outcome(s[key(p, "leak")], s[key(p, "safe")]) for s in det])) for p in pairs]


def main_test(dets: dict[str, list[dict]], rules: dict[str, list[tuple]], pairs: list[dict], key) -> dict:
    """Late and early views, balanced mean, and the three conditions of item 6."""
    clusters = sorted({p["base"] for p in pairs})
    W = resamples(clusters)
    idx = {v: [i for i, p in enumerate(pairs) if p["kind"] == v] for v in ("late", "early")}
    vals = {n: pair_values(d, pairs, key) for n, d in dets.items()}
    vals |= {n: [outcome(*x) for x in r] for n, r in rules.items()}
    out, B = {}, {}
    for n, v in vals.items():
        r = {}
        for view, ii in idx.items():
            b = boot_acc([v[i] for i in ii], [pairs[i]["base"] for i in ii], clusters, W)
            B[n, view] = b
            r[view] = {"acc": float(np.mean([v[i] for i in ii])), "ci": ci(b)}
        B[n] = (B[n, "late"] + B[n, "early"]) / 2
        r["balanced"] = {"acc": (r["late"]["acc"] + r["early"]["acc"]) / 2, "ci": ci(B[n])}
        out[n] = r
    for n in [n for n in dets if n.startswith("graph")]:
        best = max(rules, key=lambda k: out[k]["balanced"]["acc"])
        diff = ci(B[n] - B[RIVAL])
        a = out[n]["late"]["ci"][0] > 0.5 and out[n]["early"]["ci"][0] > 0.5
        b = out[n]["balanced"]["acc"] > out[best]["balanced"]["acc"]
        out[n]["conditions"] = {"a": a, "b": b, "c": diff[0] > 0, "best rule": best,
                                "difference to shortcut model": out[n]["balanced"]["acc"] - out[RIVAL]["balanced"]["acc"],
                                "difference ci": diff, "all": a and b and diff[0] > 0}
    return out


def baseline_scores(items: list[dict]) -> tuple[dict, dict]:
    """{name: per seed {id: score}} and {name: per seed validation scores}, fitted on the files of each seed."""
    from v58.detect import baselines as L
    out, val = collections.defaultdict(list), collections.defaultdict(list)
    for s in D.SEEDS:
        tr, va = load(D.DIR / f"train_s{s}.jsonl"), load(D.DIR / f"val_s{s}.jsonl")
        for n in L.FEATURES:
            f = L.fit(n, tr, s)
            out[n].append(dict(zip([r["id"] for r in items], map(float, f([r["sequence"] for r in items])))))
            val[n].append(list(zip(map(float, f([r["sequence"] for r in va])), [r["label"] == "LEAK" for r in va])))
    return out, val


def score() -> int:
    from eval.verified.real_functions import RULES, jumps
    from v58.detect import analysis as A
    if json.loads((HERE / "freeze.json").read_text()) != state():
        raise SystemExit("models, data or code are not the frozen ones")
    items = load(D.DIR / "items_v58.jsonl") + load(D.DIR / "items_real.jsonl")
    dets, val = baseline_scores(items)
    for a, name in ARMS.items():
        for s in D.SEEDS:
            run = RUNS / f"v58_{a}_s{s}"
            dets[name].append({**scores(run / "scores_v58.jsonl"), **scores(run / "scores_real.jsonl")})
            v = scores(run / "scores_val.jsonl")
            val[name].append([(v[r["id"]], r["label"] == "LEAK") for r in load(D.DIR / f"val_s{s}.jsonl")])
    chain = A.scores([r["sequence"] for r in items])
    dets["program analysis"] = [{r["id"]: -1 if c is None else c for r, c in zip(items, chain)}]
    cut = {n: [threshold(v) for v in vs] for n, vs in val.items()} | {"program analysis": [1]}
    res = {}

    # 1 main test
    early, late = D.REAL
    P = [p for p in D.real_pairs(early) if p["kind"] in ("late", "early")]
    key = lambda p, s, n=early: f"{n}/{p[s + '_id']}"
    rules = {n: [tuple(f(float(p["edits"][s][0]), *jumps(p[s])) for s in ("leak", "safe")) for p in P] for n, f in RULES.items()}
    res["main"] = main_test(dets, rules, P, key)
    # 2 other views of the real functions
    res["views"] = {}
    for view, n in (("mask", late), ("parent", early)):
        q = [p for p in D.real_pairs(n) if p["kind"] == view]
        cl = sorted({p["base"] for p in q})
        W = resamples(cl)
        res["views"][view] = {"pairs": len(q)} | {
            d: {"acc": float(np.mean(v)), "ci": ci(boot_acc(v, [p["base"] for p in q], cl, W))}
            for d, s in dets.items() for v in [pair_values(s, q, lambda p, k: key(p, k, n))]}
    # 3 v58 test part, per stratum
    te = D.rows("test")
    groups = collections.defaultdict(list)
    for p in D.pairs(te):
        groups[p["stratum"], p["kind"]].append(p)
    res["v58 pairs"] = {}
    for (st, kind), q in sorted(groups.items()):
        cl = sorted({p["base"] for p in q})
        W = resamples(cl)
        res["v58 pairs"][f"{st}, {kind}"] = {"pairs": len(q), "clusters": len(cl)} | {
            d: {"acc": float(np.mean(v)), "ci": ci(boot_acc(v, [p["base"] for p in q], cl, W))}
            for d, s in dets.items() for v in [pair_values(s, q, lambda p, k: p[k + "_id"])]}
    res["v58 auroc"] = {}
    for st in ("template", "revizor", "authored"):
        g = {l: [r["id"] for r in te if r["stratum"] == st and r["label"] == l] for l in ("LEAK", "SAFE")}
        res["v58 auroc"][st] = {"leak": len(g["LEAK"]), "safe": len(g["SAFE"])} | {
            d: float(np.mean([auroc([x[i] for i in g["LEAK"]], [x[i] for i in g["SAFE"]]) for x in s])) for d, s in dets.items()}
    # 4 realistic mix and false alarms
    mix = load(D.OUT / "test_mix.jsonl")
    pos, neg = ([r["id"] for r in mix if r["label"] == l] for l in ("LEAK", "SAFE"))
    res["mix"] = {}
    for d, ss in dets.items():
        r = collections.defaultdict(list)
        for x, c in zip(ss, cut[d]):
            a, b = np.array([x[i] for i in pos], float), np.array([x[i] for i in neg], float)
            r["auroc"].append(auroc(a, b))
            for q in (0.01, 0.05):          # strictly above the cut that at most this share of the others exceeds
                r[f"found at {q:.0%}"].append(int((a > np.sort(b)[::-1][int(q * len(b))]).sum()))
            r["found at threshold"].append(int((a >= c).sum()))
            r["false alarms at threshold"].append(float((b >= c).mean()))
        res["mix"][d] = {k: float(np.mean(v)) for k, v in r.items()}
    res["mix sizes"] = [len(pos), len(neg)]
    res["false alarms"] = {}
    for kind in ("lookalike", "ordinary"):
        ids = [r["id"] for r in te if r["stratum"] == "compiled" and r["kind"] == kind]
        res["false alarms"][kind] = {"rows": len(ids)} | {
            d: float(np.mean([np.mean([x[i] >= c for i in ids]) for x, c in zip(ss, cut[d])])) for d, ss in dets.items()}
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    (HERE / "RESULTS.md").write_text(render(res, P))
    print(render(res, P))
    return 0


def render(res, P) -> str:
    f = lambda r: f"{r['acc']:.3f} [{r['ci'][0]:.3f}–{r['ci'][1]:.3f}]"
    n = collections.Counter(p["kind"] for p in P)
    L = ["# Detectors trained on v58", "", "Generated by `python3 -m v58.detect.report score`. Rules: prereg, \"2026-12-28: training on v58 "
         "and the test on real functions\". Mean over 10 seeds.", "",
         f"## Main test: real functions, late {n['late']} pairs, early {n['early']} pairs, {len({p['base'] for p in P})} functions", "",
         "| detector | late | early | balanced |", "|---|---|---|---|"]
    L += [f"| {d} | {f(r['late'])} | {f(r['early'])} | {f(r['balanced'])} |" for d, r in res["main"].items()]
    L += ["", "| model | 6a both views above 0.5 | 6b above best rule | 6c above shortcut model | difference to shortcut model |", "|---|---|---|---|---|"]
    yn = lambda b: "yes" if b else "no"
    for d, r in res["main"].items():
        if c := r.get("conditions"):
            L.append(f"| {d} | {yn(c['a'])} | {yn(c['b'])} ({c['best rule']}) | {yn(c['c'])} | {c['difference to shortcut model']:+.3f} "
                     f"[{c['difference ci'][0]:+.3f}, {c['difference ci'][1]:+.3f}] |")
    L += ["", f"**The primary model {'passes' if res['main'][PRIMARY]['conditions']['all'] else 'does not pass'}.** The other graph models cannot take its place.", ""]
    ds = list(res["mix"])
    L += ["## Other views of the real functions (no pass mark)", "", "| view | pairs | " + " | ".join(ds) + " |", "|---|---|" + "---|" * len(ds)]
    L += [f"| {v} | {r['pairs']} | " + " | ".join(f(r[d]) for d in ds) + " |" for v, r in res["views"].items()]
    L += ["", "## v58 test part, pairs", "", "| part | pairs | clusters | " + " | ".join(ds) + " |", "|---|---|---|" + "---|" * len(ds)]
    L += [f"| {k} | {r['pairs']} | {r['clusters']} | " + " | ".join(f(r[d]) for d in ds) + " |" for k, r in res["v58 pairs"].items()]
    L += ["", "## v58 test part, AUROC over programs", "", "| stratum | leak / safe | " + " | ".join(ds) + " |", "|---|---|" + "---|" * len(ds)]
    L += [f"| {k} | {r['leak']} / {r['safe']} | " + " | ".join(f"{r[d]:.3f}" for d in ds) + " |" for k, r in res["v58 auroc"].items()]
    cols = list(res["mix"][ds[0]])
    L += ["", f"## Realistic mix: {res['mix sizes'][0]} leaking functions among {res['mix sizes'][1]} without a chain (assumed safe)", "",
          "The program analysis row is right by construction here: the others were chosen because the same census finds no chain in them.", "",
          "| detector | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    L += [f"| {d} | " + " | ".join(f"{r[c]:.3f}" for c in cols) + " |" for d, r in res["mix"].items()]
    L += ["", "## False alarms on compiled functions of the v58 test part, at the threshold chosen on validation", "",
          "| kind | rows | " + " | ".join(ds) + " |", "|---|---|" + "---|" * len(ds)]
    L += [f"| {k} | {r['rows']} | " + " | ".join(f"{r[d]:.1%}" for d in ds) + " |" for k, r in res["false alarms"].items()]
    return "\n".join(L) + "\n"


def main(argv) -> int:
    if argv == ["freeze"]:
        (HERE / "freeze.json").write_text(json.dumps(state(), indent=1) + "\n")
        print("frozen")
        return 0
    if argv == ["score"]:
        return score()
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
