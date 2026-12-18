"""Existing detectors on the frozen PHT verified set versus assumed labels (ticket 53).

Ticket "Detectors on verified versus assumed labels"
(.scratch/label-verification-replan/issues/53-detectors-verified-vs-assumed.md), plan of
record 2026-12-18, Path A step 3. The verified set (`oracle/audit/frozen/pht_r6/`) is
used for scoring only: no detector is trained, tuned or selected on it.

Fact that shapes the design: every verified pair side carries the same label as its
assumed side (558 leak sides verified leak, 307 safe sides verified safe, none flipped).
So pair accuracy on a verified pair is the same under verified and assumed labels by
construction, and the question becomes a selection one: does a detector score the
verified pairs differently from the full pool of pairs under assumed labels, and from
the pairs the verifiers did not confirm?

Views per set family (Spectre V1 pairs of the audited pair files):
  all         every pair, assumed labels
  verified    both sides in the frozen verified set
  sceptical   both sides verified under the post hoc sceptical score (ticket 52, variant f)
  unverified  the rest
Detectors (no new models):
  trivial     length, shorter, fewer fences (eval/pairs/score.py SCORERS)
  rule        no interior fence (eval/pairs/score.py `_interior`, the interior-fence rule)
  opcode GBM  eval/pairs/score.py `train_gbm` on v57/data/v57_leak_train.jsonl, seeds 0-4;
              hardware pairs whose violation the training file names are reported
              separately (leak)
  GINE        stored pair scores in eval/cluster_out/ (v57_plain, v57_cfg, v2_labels,
              v2_pairwise; 10 seeds each; v2_plain duplicates v57_plain, mean of per-seed pair accuracy);
              only pairs every seed scored; v2 arms trained on pairs_injected2_train
  FastSpec    released checkpoint (owner go-ahead 2026-12-18), run by
              eval/verified/fastspec_score.py; side score = max (and mean) window confidence
Metric: pair accuracy (leak side scores higher; tie = 1/2). 95% interval: bootstrap over
clusters (injected pairs: gadget core, union-found as in posthoc_round4; hardware pairs:
the violation `base`), 2,000 resamples, seed 20261218; for multi-seed detectors the
interval is on the seed-mean score per pair.

    python3 -m eval.verified.detectors

Writes eval/verified/DETECTORS.md and detectors.jsonl.
"""
from __future__ import annotations

import collections
import glob
import json
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from eval.pairs import score as SC  # noqa: E402
from oracle.audit import run  # noqa: E402
from oracle.audit import sources as S  # noqa: E402

FROZEN = ROOT / "oracle/audit/frozen/pht_r6/verified_set.jsonl"
OUT = Path(__file__).resolve().parent
PAIR_FILES = [f for f in run.PAIR_FILES if "linux" not in f]
# v2_plain is the v57 plain recipe retrained (pair scores equal to v57_plain within 1e-11), so it is left out
GINE = ["v57_plain", "v57_cfg", "v2_labels", "v2_pairwise"]
N_BOOT, SEED = 2000, 20261218
FAMILY = {"variants": "hw variants", "variants_pool2": "hw variants",
          "counterfactual": "hw counterfactual+nofence", "counterfactual_pool2": "hw counterfactual+nofence",
          "nofence": "hw counterfactual+nofence", "nofence_pool2": "hw counterfactual+nofence",
          "injected": "injected", "injected2": "injected2"}


def load():
    pairs = S.load_pairs(PAIR_FILES)
    core = {}
    for f in PAIR_FILES:
        for l in open(ROOT / f):
            r = json.loads(l)
            if r.get("core"):
                core[r["pair_id"]] = tuple(r["core"])
    ver, scept = {}, {}
    for r in map(json.loads, open(FROZEN)):
        ver[r["key"]] = r["label"]
        if r["in_sceptical_score"]:
            scept[r["key"]] = r["label"]
    # cluster: union cores shared by pairs (a program on two cores joins them)
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    by_key = collections.defaultdict(set)
    for p in pairs:
        c = core.get(p["pair_id"])
        if c:
            for s in ("leak", "safe"):
                by_key[p[f"{s}_key"]].add(c)
    for cs in by_key.values():
        cs = sorted(cs)
        for c in cs[1:]:
            parent[find(c)] = find(cs[0])
    for p in pairs:
        c = core.get(p["pair_id"])
        p["cluster"] = ("core", find(c)) if c else ("base", p["base"])
        p["family"] = FAMILY.get(p["set"], p["set"])
        p["leak"], p["safe"] = p["leak_seq"], p["safe_seq"]
        p["verified"] = ver.get(p["leak_key"]) == "leak" and ver.get(p["safe_key"]) == "safe"
        p["sceptical"] = scept.get(p["leak_key"]) == "leak" and scept.get(p["safe_key"]) == "safe"
    return pairs


def outcome(a, b):
    return 1.0 if a > b else 0.5 if a == b else 0.0


def boot(pairs_o: list[tuple]) -> tuple[float, float]:
    """pairs_o: (cluster, outcome). Percentile interval over cluster resamples."""
    g = collections.defaultdict(list)
    for c, o in pairs_o:
        g[c].append(o)
    cl = list(g.values())
    if len(cl) < 2:
        return float("nan"), float("nan")
    rng = random.Random(SEED)
    vals = []
    for _ in range(N_BOOT):
        s = [o for grp in (rng.choice(cl) for _ in cl) for o in grp]
        vals.append(sum(s) / len(s))
    vals.sort()
    return vals[int(0.025 * N_BOOT)], vals[int(0.975 * N_BOOT) - 1]


def gine_scores(name):
    seeds = []
    for d in sorted(glob.glob(str(ROOT / f"eval/cluster_out/{name}_s[0-9]"))):
        f = Path(d) / "pair_scores.jsonl"
        if f.exists():
            seeds.append(SC.file_scorer(f))
    return seeds


def main():
    pairs = load()
    train = [json.loads(l) for l in open(ROOT / "v57/data/v57_leak_train.jsonl")]
    # a hardware program counts as seen when the training file names its violation (as
    # eval/pairs/pool2_report.py counts it: 166 of 215 second-pool programs); sequences are
    # spelled differently in the training file, so text keys do not match
    from eval.pairs.pool2_report import _ID
    named = {m.group(0) for r in train for m in [_ID.search(r.get("group") or "")] if m}
    for p in pairs:
        m = _ID.search(p["base"] or "")
        p["in_v57_train"] = bool(m and m.group(0) in named)
    # detectors: name -> per-pair outcome list over seeds (None = not scored)
    det = {}
    for name, fn in SC.SCORERS.items():
        det[name] = [[outcome(fn(p["leak"]), fn(p["safe"])) for p in pairs]]
    gbm = []
    for seed in range(5):
        sc = SC.train_gbm(train, seed, False)
        sc.prime([p[s] for p in pairs for s in ("leak", "safe")])
        gbm.append([outcome(sc(p["leak"]), sc(p["safe"])) for p in pairs])
    det["opcode GBM"] = gbm
    for g in GINE:
        seeds = gine_scores(g)
        rows = []
        for m in seeds:
            rows.append([outcome(m[(p["pair_id"], "leak")], m[(p["pair_id"], "safe")])
                         if (p["pair_id"], "leak") in m and (p["pair_id"], "safe") in m else None for p in pairs])
        det[f"GINE {g}"] = rows
    fs = OUT / "fastspec" / "pairs_scores.jsonl"
    if fs.exists():
        sc = {r["id"]: r for r in map(json.loads, open(fs))}
        for agg in ("max", "mean"):
            def o(p, agg=agg):
                a, b = sc.get(p["leak_key"], {}).get(agg), sc.get(p["safe_key"], {}).get(agg)
                return None if a is None or b is None else outcome(a, b)
            det[f"FastSpec ({agg} window)"] = [[o(p) for p in pairs]]
    views = {"all": lambda p: True, "verified": lambda p: p["verified"], "sceptical": lambda p: p["sceptical"],
             "unverified": lambda p: not p["verified"]}
    fams = ["hw variants", "hw counterfactual+nofence", "injected", "injected2"]
    res = []
    for fam in fams:
        for vname, vf in views.items():
            idx = [i for i, p in enumerate(pairs) if p["family"] == fam and vf(p)]
            for d, seeds in det.items():
                for strat in ("all", "not in v57 train"):
                    if strat != "all" and d != "opcode GBM" and not d.startswith("GINE v57"):
                        continue
                    ii = [i for i in idx if strat == "all" or not pairs[i]["in_v57_train"]]
                    ii = [i for i in ii if all(s[i] is not None for s in seeds)]
                    if not ii:
                        res.append({"family": fam, "view": vname, "detector": d, "strat": strat, "n": 0})
                        continue
                    per_seed = [sum(s[i] for i in ii) / len(ii) for s in seeds]
                    mean_o = [(pairs[i]["cluster"], st.mean(s[i] for s in seeds)) for i in ii]
                    lo, hi = boot(mean_o)
                    res.append({"family": fam, "view": vname, "detector": d, "strat": strat, "n": len(ii),
                                "n_total": len(idx), "clusters": len({pairs[i]["cluster"] for i in ii}),
                                "acc": st.mean(per_seed), "seed_sd": st.pstdev(per_seed) if len(per_seed) > 1 else 0.0,
                                "ci": [lo, hi]})
    with open(OUT / "detectors.jsonl", "w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    f3 = lambda x: f"{x:.3f}" if x == x else "–"
    kind_rows = []
    L = ["# Detectors on the frozen PHT verified set vs assumed labels", "",
         "Ticket 53. Generated by `python3 -m eval.verified.detectors` (method in its docstring). Verified set: "
         "`oracle/audit/frozen/pht_r6/` (ticket 52). Scoring only; nothing trained or selected on it.", "",
         "Every verified side's label equals its assumed label, so on verified pairs verified and assumed pair accuracy "
         "are identical by construction; the table compares the verified subset with the whole assumed pool and with the "
         "unverified rest. Pair accuracy, mean over seeds; 95% cluster-bootstrap interval in brackets (clusters = gadget "
         "core for injected pairs, violation for hardware pairs). n = pairs scored (of the view's pairs).", "",
         "FastSpec: released checkpoint run through its own scan pipeline (`eval/verified/fastspec_score.py`; config "
         "with 8 encoder layers to match the checkpoint; reproduction check in `fastspec/check_scores.jsonl`).", ""]
    for fam in fams:
        L += [f"## {fam}", "", "| detector | " + " | ".join(views) + " |", "|---|" + "---|" * len(views)]
        for d in det:
            for strat in ("all", "not in v57 train"):
                cells = [r for r in res if r["family"] == fam and r["detector"] == d and r["strat"] == strat]
                if not cells:
                    continue
                c = {r["view"]: r for r in cells}
                row = []
                for v in views:
                    r = c.get(v)
                    if not r or not r["n"]:
                        row.append("–")
                    else:
                        row.append(f"{f3(r['acc'])} [{f3(r['ci'][0])}–{f3(r['ci'][1])}] n {r['n']}/{r['n_total']}, "
                                   f"{r['clusters']} cl")
                L.append(f"| {d}{'' if strat == 'all' else ' (not in v57 train)'} | " + " | ".join(row) + " |")
        L.append("")
    # pair kinds per view, and kind-matched comparison
    kind = lambda p: p["kind"] if p["family"] in ("injected", "injected2") else p["kind"].split("|")[-1]
    L += ["## Pair kinds per view", "", "| family | kind | all | verified |", "|---|---|---|---|"]
    kinds = collections.defaultdict(lambda: [0, 0])
    for p in pairs:
        kinds[(p["family"], kind(p))][0] += 1
        kinds[(p["family"], kind(p))][1] += p["verified"]
    L += [f"| {f} | {k} | {a} | {v} |" for (f, k), (a, v) in sorted(kinds.items())]
    L += ["", "## Kind-matched: verified vs unverified pairs of the same kind", "",
          "Only kinds that hold verified pairs. Same cells as above.", "",
          "| family | kind | detector | verified | unverified |", "|---|---|---|---|---|"]
    for (fam, k), (a, v) in sorted(kinds.items()):
        if not v:
            continue
        for d, seeds in det.items():
            cell = []
            for want in (True, False):
                ii = [i for i, p in enumerate(pairs) if p["family"] == fam and kind(p) == k and p["verified"] == want
                      and all(sd[i] is not None for sd in seeds)]
                if not ii:
                    cell.append("–")
                    continue
                acc = st.mean(sum(sd[i] for i in ii) / len(ii) for sd in seeds)
                lo, hi = boot([(pairs[i]["cluster"], st.mean(sd[i] for sd in seeds)) for i in ii])
                cell.append(f"{f3(acc)} [{f3(lo)}–{f3(hi)}] n {len(ii)}")
                kind_rows.append({"family": fam, "kind": k, "detector": d, "verified": want, "n": len(ii), "acc": acc,
                                  "ci": [lo, hi]})
            L.append(f"| {fam} | {k} | {d} | {cell[0]} | {cell[1]} |")
    with open(OUT / "detectors.jsonl", "a") as f:
        for r in kind_rows:
            f.write(json.dumps({"type": "kind_matched", **r}) + "\n")
    (OUT / "DETECTORS.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
