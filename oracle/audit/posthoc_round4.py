"""Post hoc analyses of PHT round 4, items 1-3.

Pre-registration amendment "2026-12-17 (second): post hoc analyses of PHT
round 4" in docs/prereg/2026-11-30-agreement-rules.md. Post hoc and
exploratory: nothing here replaces round 4's primary-rule result.

  1. Label source out of the quorum: Spectector (the verifier that produced the
     labels of sets `injected` and `injected2`) removed from the vote on those sets.
  2. Cluster bootstrap of the pairwise agreement statistics: whole clusters
     (programs sharing an injected core) are resampled, 10,000 resamples, seed 20261217.
  3. Planted-pointer recoveries as model leak: harness verdicts flagged
     `planted_pointer` map leak -> model_leak.

Four variants side by side: (a) round 4 as is (asserted to reproduce round 4),
(b) item 1, (c) item 3, (d) items 1 and 3. Rules, sources and statistics are
imported unchanged from run.py, rules.py, sources.py and stats.py.

    python3 -m oracle.audit.posthoc_round4 [--out oracle/audit/results/pht_round4_posthoc]
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
from pathlib import Path

from oracle.audit import rules as R
from oracle.audit import run
from oracle.audit import sources as S
from oracle.audit import stats as T

ROOT = run.ROOT
INPUTS = dict(spectector="oracle/audit/inputs/spectector_round3.jsonl",
              harness="oracle/audit/inputs/pointer_round4.jsonl",
              emulator="oracle/audit/inputs/injected_broken.jsonl",
              samples="oracle/audit/inputs/pht_samples_round4.jsonl")
LABEL_SOURCE_SETS = ("injected", "injected2")    # labels made by Spectector (label_source spectector_tainted)
CORE_FILES = ["eval/pairs/data/pairs_injected.jsonl", "eval/pairs/data/v2/pairs_injected2_train.jsonl",
              "eval/pairs/data/v2/pairs_injected2_val.jsonl", "eval/pairs/data/v2/pairs_injected2_test.jsonl"]
N_BOOT, SEED = 10_000, 20261217
VARIANTS = {"a": ("round 4 as is", False, False),
            "b": ("item 1: Spectector out of the vote on injected, injected2", True, False),
            "c": ("item 3: planted-pointer leak -> model_leak", False, True),
            "d": ("items 1 and 3", True, True)}
# Round 4 as reported (oracle/audit/results/pht_round4/report.md).
ROUND4_VERIFIED, ROUND4_AUDITED = 394, 7377


def _round4_agreement() -> dict:
    """The naive (per-program bootstrap) CIs as printed in round 4's report.md.
    Read from the report, not recomputed: run.build iterates a set of keys, so a
    recomputation's resample order (and its CI's last digit) depends on the hash seed."""
    out = {}
    text = (ROOT / "oracle/audit/results/pht_round4/report.md").read_text()
    num = r"(-?[0-9.]+) \((-?[0-9.]+)–(-?[0-9.]+)\)"
    for m in re.finditer(rf"^\| ([a-z]+ / [a-z]+) \| (\d+) \| {num} \| {num} \| {num} \|", text, re.M):
        g = m.groups()
        out[g[0]] = {"n": int(g[1]), "ci": {s: (float(g[3 + 3 * i]), float(g[4 + 3 * i]))
                                            for i, s in enumerate(("raw", "kappa", "ac1"))}}
    return out


def round4_buckets() -> dict:
    """Per-set, per-side bucket counts from round 4's own matrix.jsonl."""
    c = collections.defaultdict(collections.Counter)
    for r in map(json.loads, open(ROOT / "oracle/audit/results/pht_round4/matrix.jsonl")):
        c[f"{r['set']}|{r['side']}"][r["bucket"]] += 1
    return {k: dict(v) for k, v in sorted(c.items())}


def args_round4(input_class: str | None = None) -> argparse.Namespace:
    return argparse.Namespace(round=4, phase="b", out=None,
                              input_class=input_class or str(Path.home() / "specexec-archive/audit25/input_class.json"),
                              **{k: str(ROOT / v) for k, v in INPUTS.items()})


def rescore(pairs, matrix, sources, drop_label_source: bool, pointer_model_leak: bool) -> dict:
    """key -> (verdicts, Outcome) under the variant."""
    sets_of = collections.defaultdict(set)
    for p in pairs:
        for s in ("leak", "safe"):
            sets_of[p[f"{s}_key"]].add(p["set"])
    harn = sources["harness"]
    out = {}
    for k, m in matrix.items():
        v = dict(m["verdicts"])
        if drop_label_source and sets_of[k] & set(LABEL_SOURCE_SETS):
            # a key on an injected set and on another set would be ambiguous; none exists in round 4
            assert sets_of[k] <= set(LABEL_SOURCE_SETS), (k, sets_of[k])
            v.pop("spectector", None)
        if pointer_model_leak and v.get("harness") == R.LEAK and k in harn \
                and "planted_pointer" in harn[k].meta.get("flags", []):
            v["harness"] = R.MODEL_LEAK
        out[k] = (v, R.primary(v, run.MECH))
    return out


def summarise(pairs, scored, samples) -> dict:
    buckets = collections.defaultdict(collections.Counter)
    for p in pairs:
        for s in ("leak", "safe"):
            buckets[(p["set"], s)][scored[p[f"{s}_key"]][1].bucket] += 1
    pc = collections.Counter()
    for p in pairs:
        pc[(p["set"], R.pair(scored[p["leak_key"]][1], scored[p["safe_key"]][1]))] += 1
    # samples and controls: as run.report (the samples carry no planted-pointer verdict and
    # no injected set, so neither item changes them)
    ctrl, smp = [], []
    for s in samples:
        o = R.primary(s["verdicts"], s["mechanism"])
        if s.get("role") in ("positive", "negative"):
            ctrl.append((s["mechanism"], s["role"], o))
        else:
            smp.append(o)
    audited = [o for _, o in scored.values()] + smp
    ver = sum(o.bucket in R.VERIFIED for o in audited)
    rej = R.rejection(ctrl, ver / len(audited) if audited else 0.0)
    return {"verified": ver, "audited": len(audited),
            "buckets": {f"{st}|{s}": dict(c) for (st, s), c in sorted(buckets.items())},
            "pairs": {st: {"verified_pair": pc[(st, "verified_pair")], "not_verified": pc[(st, "not_verified")]}
                      for st in sorted({p["set"] for p in pairs})},
            "rejection": rej}


# ----------------------------------------------------------------- item 2
def clusters_by_key() -> tuple[dict[str, tuple], int]:
    """key -> cluster id. A key's cluster is tuple(core). A program that appears in
    pairs with different cores (70 in round 4) joins those cores into one cluster
    (union-find over cores), so a program is never split across clusters. Returns
    the map and the number of programs with more than one core."""
    cores_of = collections.defaultdict(set)
    for f in CORE_FILES:
        for line in open(ROOT / f):
            r = json.loads(line)
            if r.get("cls") != "SPECTRE_V1" or not r.get("core"):
                continue
            for side in ("leak", "safe"):
                cores_of[S.key(r[side])].add(tuple(r["core"]))
    parent: dict[tuple, tuple] = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for cs in cores_of.values():
        cs = sorted(cs)
        for c in cs[1:]:
            parent[find(c)] = find(cs[0])
    multi = sum(len(cs) > 1 for cs in cores_of.values())
    return {k: find(min(cs)) for k, cs in cores_of.items()}, multi


def cluster_bootstrap(items: list[tuple[object, tuple[str, str]]], n_boot=N_BOOT, seed=SEED) -> dict:
    """items: (cluster id, (a, b)) for co-adjudicated programs. Resamples whole clusters."""
    groups = collections.defaultdict(list)
    for c, pr in items:
        groups[c].append(pr)
    cl = list(groups.values())
    rng = random.Random(seed)
    vals = {"raw": [], "kappa": [], "ac1": []}
    fns = {"raw": T.raw, "kappa": T.cohen_kappa, "ac1": T.gwet_ac1}
    for _ in range(n_boot):
        sample = [pr for g in (rng.choice(cl) for _ in cl) for pr in g]
        for name, fn in fns.items():
            v = fn(sample)
            if v == v:
                vals[name].append(v)
    ci = {}
    for name, vs in vals.items():
        vs.sort()
        ci[name] = ((vs[int(0.025 * len(vs))], vs[min(len(vs) - 1, int(0.975 * len(vs)))])
                    if vs else (float("nan"), float("nan")))
    return {"n_clusters": len(cl), "ci": ci}


def agreement_rows(matrix) -> list[dict]:
    round4 = _round4_agreement()
    cores, multi = clusters_by_key()
    rows = []
    for a, b in (("harness", "spectector"), ("spectector", "revizor")):
        items = []
        for k in sorted(matrix):                  # fixed order: the bootstrap is then reproducible
            m = matrix[k]
            pr = (run.reduce(m["verdicts"].get(a)), run.reduce(m["verdicts"].get(b)))
            if None not in pr:
                items.append((cores.get(k, ("own", k)), pr))
        naive = T.agreement([pr for _, pr in items])
        rep = round4[f"{a} / {b}"]
        assert rep["n"] == naive["n"], (a, b, rep["n"], naive["n"])
        cb = cluster_bootstrap(items)
        rows.append({"verifiers": f"{a} / {b}", "n": naive["n"], "n_clusters": cb["n_clusters"],
                     "n_with_core": sum(c[0] != "own" for c, _ in items), "programs_multi_core": multi,
                     "raw": naive["raw"], "kappa": naive["kappa"], "ac1": naive["ac1"],
                     "naive_ci": rep["ci"],
                     "cluster_ci": cb["ci"]})
    return rows


# ----------------------------------------------------------------- report
def render(results: dict, agree: list[dict], sets: list[str]) -> str:
    f3 = lambda x: f"{x:.3f}" if x == x else "–"
    ci = lambda c: f"{f3(c[0])}–{f3(c[1])}"
    L = ["# PHT round 4: post hoc analyses (items 1-3)", "",
         "Amendment 2026-12-17 (second) of `docs/prereg/2026-11-30-agreement-rules.md`. **Post hoc and "
         "exploratory**: reported beside round 4 (`oracle/audit/results/pht_round4/`), never instead of it. "
         "Round 4's primary-rule result stands as reported.", "",
         "Variants: " + "; ".join(f"({v}) {d}" for v, (d, _, _) in VARIANTS.items()) + ".", "",
         "Item 1 removes Spectector, the source of the labels of `injected` and `injected2` "
         "(`label_source: spectector_tainted`), from the vote on those sets' programs only. "
         "Item 3 maps the planted-pointer front end's `leak` (harness verdicts flagged `planted_pointer`) to "
         "`model_leak`, so it no longer reaches tier A alone. The separately judged samples and controls carry "
         "neither (no injected set, no planted-pointer verdict) and are the same in every variant.", "",
         "## Verified share and rejection test", "",
         "| variant | verified of audited V1 programs and samples | share | rejection test |", "|---|---|---|---|"]
    for v, r in results.items():
        rej = r["rejection"]
        L.append(f"| ({v}) | {r['verified']} of {r['audited']} | {r['verified'] / r['audited']:.1%} | "
                 + ("REJECTED: " + "; ".join(rej["reasons"]) if rej["rejected"] else "stands") + " |")
    L += ["", "## Verified pairs per set", "", "| set | " + " | ".join(f"({v})" for v in results) + " |",
          "|---|" + "---|" * len(results)]
    for st in sets:
        L.append(f"| {st} | " + " | ".join(str(r["pairs"][st]["verified_pair"]) for r in results.values()) + " |")
    L.append("| total | " + " | ".join(str(sum(x["verified_pair"] for x in r["pairs"].values()))
                                       for r in results.values()) + " |")
    for v, r in results.items():
        L += ["", f"## Buckets per pair set and side, variant ({v}): {VARIANTS[v][0]}", "",
              "| set | side | " + " | ".join(R.BUCKETS) + " |", "|---|---|" + "---|" * len(R.BUCKETS)]
        for ss, c in r["buckets"].items():
            st, s = ss.split("|")
            L.append(f"| {st} | {s} | " + " | ".join(str(c.get(b, 0)) for b in R.BUCKETS) + " |")
    L += ["", "## Item 2: pairwise agreement with a cluster bootstrap", "",
          f"Co-adjudicated programs of round 4 (variant a; items 1 and 3 change no verifier's leak/safe reduction). "
          f"Cluster = programs sharing an injected core (`core` of the V1 pair records in the non-renamed "
          f"injected pair files); a program without a core is its own cluster; a program on pairs with different cores "
          f"({agree[0]['programs_multi_core']} programs) joins those cores into one cluster. Cluster CI: {N_BOOT:,} resamples "
          f"of whole clusters, seed {SEED}, percentile 2.5/97.5. Naive CI: as printed in round 4's report (per-program bootstrap, "
          f"`stats.bootstrap`, 2,000 resamples, seed 20261208).", "",
          "| verifiers | n | clusters (programs with a core) | raw | naive CI | cluster CI | Cohen's kappa | naive CI | cluster CI | Gwet's AC1 | naive CI | cluster CI |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in agree:
        L.append(f"| {a['verifiers']} | {a['n']} | {a['n_clusters']} ({a['n_with_core']}) | "
                 + " | ".join(f"{f3(a[s])} | {ci(a['naive_ci'][s])} | {ci(a['cluster_ci'][s])}"
                              for s in ("raw", "kappa", "ac1")) + " |")
    return "\n".join(L) + "\n"


def compute(input_class: str | None = None):
    a = args_round4(input_class)
    run.check_registry()
    pairs, matrix, sources = run.build(a)
    samples = [json.loads(l) for l in open(a.samples)]
    results, scored_all = {}, {}
    for v, (_, drop, ptr) in VARIANTS.items():
        scored = rescore(pairs, matrix, sources, drop, ptr)
        scored_all[v] = scored
        results[v] = summarise(pairs, scored, samples)
    # (a) must reproduce round 4: verified count and per-set buckets (from run.build's own outcomes)
    ra = results["a"]
    assert (ra["verified"], ra["audited"]) == (ROUND4_VERIFIED, ROUND4_AUDITED), (ra["verified"], ra["audited"])
    for k, m in matrix.items():
        assert scored_all["a"][k][1].bucket == m["outcome"].bucket, k
    assert ra["buckets"] == round4_buckets(), "variant (a) per-set buckets differ from round 4's matrix.jsonl"
    return pairs, matrix, scored_all, results


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="oracle/audit/results/pht_round4_posthoc")
    ap.add_argument("--input-class", default=None)
    a = ap.parse_args(argv)
    pairs, matrix, scored_all, results = compute(a.input_class)
    agree = agreement_rows(matrix)
    sets = sorted({p["set"] for p in pairs})
    out = ROOT / a.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "rescore.md").write_text(render(results, agree, sets))
    with open(out / "rescore.jsonl", "w") as f:
        for v, r in results.items():
            f.write(json.dumps({"type": "summary", "variant": v, "description": VARIANTS[v][0], **r}) + "\n")
        for row in agree:
            f.write(json.dumps({"type": "agreement", "variant": "a", **row}) + "\n")
        for p in pairs:
            for s in ("leak", "safe"):
                k = p[f"{s}_key"]
                f.write(json.dumps({"type": "program", "pair_id": p["pair_id"], "set": p["set"], "side": s,
                                    "key": k, "buckets": {v: sc[k][1].bucket for v, sc in scored_all.items()},
                                    "labels": {v: sc[k][1].label for v, sc in scored_all.items()}}) + "\n")
    print((out / "rescore.md").read_text())


if __name__ == "__main__":
    main()
