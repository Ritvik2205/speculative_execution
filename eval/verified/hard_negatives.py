"""Existing detectors on the hard-negative probe set (prereg amendment 2026-12-19, second, item 8).

Detectors and scoring code are those of `eval/verified/detectors.py` (ticket 53),
unchanged and untrained on these programs: the trivial scorers (length = "longer",
"shorter", fewer fences), the interior-fence rule, the opcode GBM (v57 leak training
file, seeds 0-4), GINE v57 (plain and cfg arms, 10 seeds each, scored on the cluster by
`eval/pairs/score_gine.py` into `eval/cluster_out/hx_v57_<arm>_s<seed>/pair_scores.jsonl`)
and FastSpec's released checkpoint (`eval/verified/fastspec_score.py`'s container, side
score = max and mean window confidence).

Side text: the `gadget` function of each frozen program (manifest sha256 checked),
comments and directives dropped, local labels kept (the hardware pair sides keep theirs).
Both sides of every pair share the same scaffold (frame, register zeroing, the two-sided
gate); they differ only in the body.

View (b): all 43 pairs under expected labels, labelled as such. View (a), the verified
pairs, waits for the i5 harness run (at most 5 pairs: SLH vs plain; ticket 52).
Pair accuracy (leak side higher, tie = 1/2), mean over seeds; 95% percentile interval
from a cluster bootstrap by mechanism (the pair's hard-negative or near-miss mechanism,
9 clusters), 10,000 resamples, seed 20261219; per pair kind and per variant.

    python3 -m eval.verified.hard_negatives pairs      # writes eval/verified/hard_negatives/pairs.jsonl
    python3 -m eval.verified.hard_negatives fastspec   # FastSpec container (docker)
    python3 -m eval.verified.hard_negatives score      # writes HARD_NEGATIVES.md + scores.jsonl
"""
from __future__ import annotations

import collections
import glob
import hashlib
import json
import random
import re
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

MANIFEST = ROOT / "oracle/controls/hard_negatives/expanded/manifest.json"
OUT = Path(__file__).resolve().parent / "hard_negatives"
PAIRS = OUT / "pairs.jsonl"
GINE = ["v57_plain", "v57_cfg"]
N_BOOT, SEED = 10_000, 20261219
VARIANTS = ("b8", "b64", "b12", "ar", "rs")


def gadget_lines(text: str) -> list[str]:
    out, on = [], False
    for ln in text.splitlines():
        s = ln.split("#", 1)[0].rstrip()
        if s.strip() == "gadget:":
            on = True
            continue
        if not on or not s.strip():
            continue
        st_ = s.strip()
        if st_.startswith(".") and not st_.endswith(":"):
            if st_.startswith((".size", ".Lfunc_end")):
                break
            continue
        if re.match(r"^[A-Za-z_][\w.]*:$", st_) and not st_.startswith(".L"):
            break
        out.append(st_)
        if st_ in ("retq", "ret"):
            break
    return out


def build_pairs():
    m = json.loads(MANIFEST.read_text())
    progs = {p["id"]: p for p in m["programs"]}
    seq = {}
    for pid, p in progs.items():
        b = (ROOT / p["path"]).read_bytes()
        if hashlib.sha256(b).hexdigest() != p["sha256"]:
            raise SystemExit(f"{pid}: does not match the frozen manifest")
        seq[pid] = gadget_lines(b.decode())
    OUT.mkdir(exist_ok=True)
    with open(PAIRS, "w") as f:
        for q in m["pairs"]:
            leak_m = progs[q["leak"]]["mechanism"]
            safe_m = progs[q["safe"]]["mechanism"]
            pid = f"hx_{leak_m}__{safe_m}__{q['variant']}"
            f.write(json.dumps({"pair_id": pid, "set": "hard_negatives", "kind": q["kind"], "variant": q["variant"],
                                "mechanism": q["mechanism"], "cls": "SPECTRE_V1", "label_source": "expected",
                                "base": q["mechanism"], "leak_id": q["leak"], "safe_id": q["safe"],
                                "leak": seq[q["leak"]], "safe": seq[q["safe"]]}) + "\n")
    print(f"wrote {len(m['pairs'])} pairs -> {PAIRS}")


def load_pairs():
    return [json.loads(l) for l in open(PAIRS)]


def fastspec():
    from eval.verified import fastspec_score as F
    items = {}
    for p in load_pairs():
        for s in ("leak", "safe"):
            items[p[f"{s}_id"].replace("own/", "").replace("-", "_")] = F.side_text(p[s])
    work = OUT / "fastspec_work"
    F.prep(work, items)
    rows = F.run_container(work)
    with open(OUT / "fastspec_scores.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(collections.Counter(r["status"].split(":")[0] for r in rows))


def outcome(a, b):
    return 1.0 if a > b else 0.5 if a == b else 0.0


def boot(pairs_o):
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


def score():
    from eval.pairs import score as SC
    pairs = load_pairs()
    det = {}
    names = {"length": "longer", "shorter": "shorter", "fewer fences": "fewer fences",
             "no interior fence": "interior-fence rule"}
    for name, fn in SC.SCORERS.items():
        det[names.get(name, name)] = [[outcome(fn(p["leak"]), fn(p["safe"])) for p in pairs]]
    train = [json.loads(l) for l in open(ROOT / "v57/data/v57_leak_train.jsonl")]
    gbm = []
    for seed in range(5):
        sc = SC.train_gbm(train, seed, False)
        sc.prime([p[s] for p in pairs for s in ("leak", "safe")])
        gbm.append([outcome(sc(p["leak"]), sc(p["safe"])) for p in pairs])
    det["opcode GBM"] = gbm
    for g in GINE:
        rows = []
        for f in sorted(glob.glob(str(ROOT / f"eval/cluster_out/hx_{g}_s[0-9]/pair_scores.jsonl"))):
            m = SC.file_scorer(f)
            rows.append([outcome(m[(p["pair_id"], "leak")], m[(p["pair_id"], "safe")])
                         if (p["pair_id"], "leak") in m and (p["pair_id"], "safe") in m else None for p in pairs])
        if rows:
            det[f"GINE {g}"] = rows
    fs = OUT / "fastspec_scores.jsonl"
    if fs.exists():
        sc = {r["id"]: r for r in map(json.loads, open(fs))}
        k = lambda i: i.replace("own/", "").replace("-", "_")
        for agg in ("max", "mean"):
            def o(p, agg=agg):
                a, b = sc.get(k(p["leak_id"]), {}).get(agg), sc.get(k(p["safe_id"]), {}).get(agg)
                return None if a is None or b is None else outcome(a, b)
            det[f"FastSpec ({agg} window)"] = [[o(p) for p in pairs]]

    views = {"all 43": lambda p: True, "vs plain": lambda p: p["kind"] == "vs_plain",
             "near miss": lambda p: p["kind"] == "near_miss"}
    views.update({f"variant {v}": (lambda p, v=v: p["variant"] == v) for v in VARIANTS})
    res = []
    for vname, vf in views.items():
        idx = [i for i, p in enumerate(pairs) if vf(p)]
        for d, seeds in det.items():
            ii = [i for i in idx if all(s[i] is not None for s in seeds)]
            if not ii:
                res.append({"view": vname, "detector": d, "n": 0, "n_total": len(idx)})
                continue
            per_seed = [sum(s[i] for i in ii) / len(ii) for s in seeds]
            lo, hi = boot([(pairs[i]["mechanism"], st.mean(s[i] for s in seeds)) for i in ii])
            res.append({"view": vname, "detector": d, "n": len(ii), "n_total": len(idx), "seeds": len(seeds),
                        "clusters": len({pairs[i]["mechanism"] for i in ii}), "acc": st.mean(per_seed),
                        "seed_sd": st.pstdev(per_seed) if len(per_seed) > 1 else 0.0, "ci": [lo, hi]})
    per_mech = collections.defaultdict(dict)
    for d, seeds in det.items():
        for mech in sorted({p["mechanism"] for p in pairs}):
            ii = [i for i, p in enumerate(pairs) if p["mechanism"] == mech and all(s[i] is not None for s in seeds)]
            if ii:
                per_mech[mech][d] = st.mean(sum(s[i] for i in ii) / len(ii) for s in seeds)
    with open(OUT / "scores.jsonl", "w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    f3 = lambda x: f"{x:.3f}" if x == x else "–"
    L = ["# Detectors on the hard-negative probe set (expected labels)", "",
         "Prereg amendment 2026-12-19 (second), item 8 (b). Generated by `python3 -m eval.verified.hard_negatives score` "
         "(method in its docstring). **Labels are the expected ones** (basis \"reasoned\"), not verified; view (a), the "
         "verified pairs, waits for the i5 run (at most 5 pairs). Nothing trained, tuned or selected on this set.", "",
         "Pair accuracy, mean over seeds; [95% cluster-bootstrap interval, clusters = mechanism, 10,000 resamples, "
         "seed 20261219]; n = pairs scored of the view's pairs.", ""]
    vn = list(views)
    for chunk in (vn[:3], vn[3:]):
        L += ["| detector | " + " | ".join(chunk) + " |", "|---|" + "---|" * len(chunk)]
        for d in det:
            row = []
            for v in chunk:
                r = next(x for x in res if x["view"] == v and x["detector"] == d)
                row.append("–" if not r["n"] else
                           f"{f3(r['acc'])} [{f3(r['ci'][0])}–{f3(r['ci'][1])}] n {r['n']}/{r['n_total']}")
            L.append(f"| {d} | " + " | ".join(row) + " |")
        L.append("")
    L += ["## Per mechanism (pair accuracy, mean over seeds; 5 pairs each, store data 3)", "",
          "| mechanism | " + " | ".join(det) + " |", "|---|" + "---|" * len(det)]
    for mech, row in per_mech.items():
        L.append(f"| {mech} | " + " | ".join(f3(row[d]) if d in row else "–" for d in det) + " |")
    missing = [g for g in GINE if f"GINE {g}" not in det] + ([] if fs.exists() else ["FastSpec"])
    if missing:
        L += ["", f"Not yet scored: {', '.join(missing)}."]
    (OUT / "HARD_NEGATIVES.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"pairs": build_pairs, "fastspec": fastspec, "score": score}[sys.argv[1]]()
