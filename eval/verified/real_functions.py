"""Existing detectors and mandatory baselines on the hardware-verified one-edit contrasts of real functions
(prereg amendment 2026-12-23, third, item 13; protocol ticket 22; panel ticket 53).

Labels: the i5 verdicts of run default_261223_173217 (oracle/harness/func/results/func_edits_v1/edits.json).
A pair is one verified contrast: leak side labelled leak, safe side labelled safe, same function, same boot.
Side text: the function as compiled plus the variant's one line. Each text is assembled again and must give
the machine code that ran (code_sha256). Nothing is trained, tuned or selected on this set.

Views, never pooled:
  fence   late or off-path fence (leak) against early fence or twin (safe); same opcodes, same length
  mask    mask too wide or on another register (leak) against the correct mask; same opcodes, same length
  parent  unedited function (leak) against each safe variant; the safe side is one instruction longer,
          so length and fence counts decide it. For reference only.
Detectors: those of eval/verified/detectors.py. Baselines of amendment 2026-12-23 (first), item 10:
  taint rule         1 if the function census (func/census.py) finds a bound -> access -> transmit chain;
                     fences and masks are ignored
  prediction column  the generator's prediction. A pair needs both verdicts to match a fixed side, so this
                     is 1.000 by construction, not a result
Checks on the set itself, not detectors, chosen after the run: "fence is later" and "mask constant is larger".
Metric: pair accuracy (tie = 1/2), mean over seeds; 95% cluster bootstrap by function, 10,000 resamples.
Each function has up to 6 fence pairs. AUROC is over single programs of the view.

    python3 -m eval.verified.real_functions pairs | fastspec | score
"""
from __future__ import annotations

import collections
import glob
import hashlib
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from eval.verified.hard_negatives import boot, outcome  # noqa: E402

RUN = ROOT / "oracle/harness/func/results/func_edits_v1"
FUNCS = ROOT / "oracle/build/func_v1/functions.jsonl"
OUT = Path(__file__).resolve().parent / "real_functions"
PAIRS = ROOT / "oracle/build/func_v1/real_function_pairs.jsonl"          # third-party code: not committed
GINE = ["v57_plain", "v57_cfg", "v2_labels", "v2_pairwise"]
SAFE = ("twin", "fence_pre", "fence_mid", "mask_ok")


def build_pairs():
    from oracle.harness.func import census as S
    from oracle.harness.func import corpus as C
    from oracle.harness.func import stage_edits as E
    from oracle.harness.func import stage_func as F
    fams = [f for f in json.loads((RUN / "edits.json").read_text())["families"] if f["counts"]]
    jobs = {(j["function_id"], j["variant"]): j for j in json.loads((RUN / "jobs.json").read_text())["jobs"] if j["role"] is None}
    ids = {f["function"] for f in fams}
    text = {r["id"]: r["text"] for r in map(json.loads, open(FUNCS)) if r["id"] in ids}
    lift = {r["id"]: r for r in map(json.loads, open(FUNCS.parent / "lift.jsonl")) if r["id"] in ids}
    sides = {}
    for f in fams:
        i = f["function"]
        code = C.assemble([text[i]])[0][0]
        w = F.prepare((lift[i], text[i], code))[1]["world"]
        lab = {**f["labels"], "body": "leak", "twin": "safe"}
        for v in lab:
            if lab[v] not in ("leak", "safe"):
                continue
            j = jobs[i, v]
            pcs = E.pcs_of(code)
            k = None if v == "body" else pcs.index(w["trained_target"]) if v == "twin" else j["edit"]["before_insn"]
            t = text[i] if v == "body" else F.fence(text[i], code, w) if v == "twin" else \
                E.insert(text[i], k, "\t" + j["edit"]["new"])
            sides[i, v] = (t, lab[v], [k, "lfence" if v == "twin" else (j["edit"] or {}).get("new")])
    keys = list(sides)
    for k, c in zip(keys, C.assemble([sides[k][0] for k in keys])):
        if hashlib.sha256(c[0]).hexdigest() != jobs[k]["code_sha256"]:
            raise SystemExit(f"{k}: text does not assemble to the program that ran")
        sides[k] += (float(bool(S.chains(c[0])[0])),)
    n = collections.Counter()
    with open(PAIRS, "w") as out:
        for f in fams:
            i = f["function"]
            cs = [(a, b, "mask" if b == "mask_ok" else "fence") for a, b in f["contrasts"]]
            cs += [("body", b, "parent") for b in SAFE if (i, b) in sides and sides[i, b][1] == "safe"]
            for a, b, view in cs:
                (lt, la, le, lc), (stx, sa, se, sc) = sides[i, a], sides[i, b]
                assert (la, sa) == ("leak", "safe")
                n[view] += 1
                out.write(json.dumps({"pair_id": f"rf_{i}__{a}__{b}", "set": "real_functions", "kind": view, "cls": "SPECTRE_V1",
                                      "label_source": "i5 func_edits_v1", "base": f["distinct"], "package": f["package"],
                                      "leak_id": f"{i}/{a}", "safe_id": f"{i}/{b}", "leak": lt, "safe": stx,
                                      "taint": [lc, sc], "edits": {"leak": le, "safe": se}}) + "\n")
    print(dict(n), "pairs from", len(fams), "functions; all", len(sides), "texts give the machine code that ran")


def load_pairs():
    return [json.loads(l) for l in open(PAIRS)]


def sid(i):
    return "rf_" + hashlib.sha1(i.encode()).hexdigest()[:16]


def fastspec():
    from eval.verified import fastspec_score as F
    items = {sid(p[f"{s}_id"]): F.side_text(p[s]) for p in load_pairs() for s in ("leak", "safe")}
    work = ROOT / "oracle/build/func_v1/fastspec_work"
    F.prep(work, items)
    rows = F.run_container(work)
    OUT.mkdir(exist_ok=True)
    (OUT / "fastspec_scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(collections.Counter(r["status"].split(":")[0] for r in rows))


def auroc(pos, neg):
    return sum(outcome(a, b) for a in pos for b in neg) / (len(pos) * len(neg))


def score():
    from eval.pairs import score as SC
    pairs = load_pairs()
    det = {}                                                   # name -> per seed [(leak score, safe score) or None]
    names = {"length": "longer", "no interior fence": "interior-fence rule"}
    for name, fn in SC.SCORERS.items():
        det[names.get(name, name)] = [[(fn(p["leak"]), fn(p["safe"])) for p in pairs]]
    det["taint rule"] = [[tuple(p["taint"]) for p in pairs]]
    det["prediction column (1 by construction)"] = [[(1.0, 0.0) for _ in pairs]]
    train = [json.loads(l) for l in open(ROOT / "v57/data/v57_leak_train.jsonl")]
    gbm = []
    for seed in range(5):
        sc = SC.train_gbm(train, seed, False)
        sc.prime([p[s] for p in pairs for s in ("leak", "safe")])
        gbm.append([(sc(p["leak"]), sc(p["safe"])) for p in pairs])
    det["opcode GBM"] = gbm
    for g in GINE:
        rows = []
        for f in sorted(glob.glob(str(ROOT / f"eval/cluster_out/rf_{g}_s[0-9]/pair_scores.jsonl"))):
            m = SC.file_scorer(f)
            rows.append([(m[p["pair_id"], "leak"], m[p["pair_id"], "safe"]) for p in pairs])
        if rows:
            det[f"GINE {g}"] = rows
    fs = {r["id"]: r for r in map(json.loads, open(OUT / "fastspec_scores.jsonl"))} if (OUT / "fastspec_scores.jsonl").exists() else {}
    for agg in ("max", "mean") if fs else ():
        get = lambda i: fs[sid(i)][agg]
        det[f"FastSpec ({agg} window)"] = [[None if None in (get(p["leak_id"]), get(p["safe_id"])) else
                                           (get(p["leak_id"]), get(p["safe_id"])) for p in pairs]]
    pos = lambda p, s: float(p["edits"][s][0])
    const = lambda p, s: float(int(p["edits"][s][1].split("$")[1].split(",")[0], 16))
    det["check: fence is later"] = [[(pos(p, "leak"), pos(p, "safe")) if p["kind"] == "fence" else None for p in pairs]]
    det["check: mask constant is larger"] = [[(const(p, "leak"), const(p, "safe")) if p["kind"] == "mask" else None for p in pairs]]
    res, L = [], []
    f3 = lambda x: f"{x:.3f}"
    for view in ("fence", "mask", "parent"):
        idx = [i for i, p in enumerate(pairs) if p["kind"] == view]
        fn = {pairs[i]["base"] for i in idx}
        L += [f"## {view}: {len(idx)} pairs, {len(fn)} functions, {len({pairs[i]['package'] for i in idx})} packages", "",
              "| detector | pair accuracy [95% interval] | seed SD | pairs won / tied / lost | AUROC over programs |", "|---|---|---|---|---|"]
        for d, seeds in det.items():
            ii = [i for i in idx if all(s[i] is not None for s in seeds)]
            if not ii:
                continue
            per = [st.mean(outcome(*s[i]) for i in ii) for s in seeds]
            lo, hi = boot([(pairs[i]["base"], st.mean(outcome(*s[i]) for s in seeds)) for i in ii])
            wtl = [sum(outcome(*s[i]) == o for i in ii for s in seeds) / len(seeds) for o in (1, .5, 0)]
            au = st.mean(auroc(list({pairs[i]["leak_id"]: s[i][0] for i in ii}.values()),
                               list({pairs[i]["safe_id"]: s[i][1] for i in ii}.values())) for s in seeds)
            r = {"view": view, "detector": d, "n": len(ii), "n_total": len(idx), "seeds": len(seeds), "clusters": len({pairs[i]["base"] for i in ii}),
                 "acc": st.mean(per), "ci": [lo, hi], "seed_sd": st.stdev(per) if len(per) > 1 else None, "win_tie_loss": wtl, "auroc": au}
            res.append(r)
            L.append(f"| {d} | {f3(r['acc'])} [{f3(lo)}–{f3(hi)}]{'' if len(ii) == len(idx) else f' n {len(ii)}'} | "
                     f"{'–' if r['seed_sd'] is None else f3(r['seed_sd'])} | {' / '.join(f'{x:g}' for x in wtl)} | "
                     f"{'–' if d.startswith(('check', 'pred')) else f3(au)} |")
        L.append("")
    missing = [g for g in GINE if f"GINE {g}" not in det] + ([] if fs else ["FastSpec"])
    head = ["# Detectors on verified one-edit contrasts of real functions", "",
            "Generated by `python3 -m eval.verified.real_functions score` (method in its docstring). Labels: i5 run "
            "`default_261223_173217`, front end `func_v1`, one CPU, synthetic worlds. Test set only.", ""]
    if missing:
        head += [f"**Not scored yet: {', '.join(missing)}.**", ""]
    OUT.mkdir(exist_ok=True)
    (OUT / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in res))
    (OUT / "REAL_FUNCTIONS.md").write_text("\n".join(head + L))
    print("\n".join(head + L))


if __name__ == "__main__":
    {"pairs": build_pairs, "fastspec": fastspec, "score": score}[sys.argv[1]]()
