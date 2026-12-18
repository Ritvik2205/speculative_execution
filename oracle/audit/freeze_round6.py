"""Freeze the PHT verified set after round 6 and re-score it (ticket 52, Path A step 1).

Freeze: PHT round 6's inputs (amendment 2026-12-18, second) run through the unchanged
primary rule (`run.build`, `rules.primary`); the verified set (tiers A, B and verified
safe), with every program's per-verifier verdicts, bucket, tier and label, is written to
`oracle/audit/frozen/pht_r6/` together with the sha256 of every input file and the commit
it was built from. Asserted to reproduce round 6's reported 546 of 7,377.

Re-score (post hoc and exploratory, amendment 2026-12-17 (second), items 1-4, applied to
the frozen set; never replaces round 6's result):
  (a) as frozen;
  (b) item 1: label source out of the quorum (Spectector off the vote on `injected`,
      `injected2`, whose labels it made);
  (c) item 3: planted-pointer recoveries as model leak;
  (d) items 1 and 3;
  (e) item 4 category applied: sides found to be **label errors** by the degenerate-branch
      control (`oracle/audit/results/pht_round4_posthoc/degenerate/verdicts.jsonl`: the
      leak becomes safe once the jump to the next instruction is removed) leave the
      verified set; the Spectector verdicts it used are unchanged in round 6 (injected
      sides were not rerun), so the control carries over;
  (f) items 1, 3 and 4 together (the sceptical reviewer's score).
Item 2: pairwise agreement with a cluster bootstrap over injected cores (hardware
programs, which have no injected core, are their own cluster; a second line clusters
hardware programs by Revizor violation group, a choice made here, not pre-registered).
Hard negatives are not run: they need their own dated amendment (ticket 52).

    python3 -m oracle.audit.freeze_round6
"""
from __future__ import annotations

import argparse
import dataclasses
import collections
import hashlib
import json
from pathlib import Path

from oracle.audit import posthoc_round4 as P
from oracle.audit import rules as R
from oracle.audit import run
from oracle.audit import stats as T

ROOT = run.ROOT
INPUTS = dict(spectector="oracle/audit/inputs/spectector_round6.jsonl",
              harness="oracle/audit/inputs/pointer_round4.jsonl",
              emulator="oracle/audit/inputs/injected_broken.jsonl",
              samples="oracle/audit/inputs/pht_samples_round6.jsonl")
ROUND6_VERIFIED, ROUND6_AUDITED = 546, 7377
DEGENERATE = ROOT / "oracle/audit/results/pht_round4_posthoc/degenerate/verdicts.jsonl"
FROZEN = ROOT / "oracle/audit/frozen/pht_r6"
OUT = ROOT / "oracle/audit/results/pht_round6_posthoc"
VARIANTS = {"a": "as frozen (round 6)", "b": "item 1: label source out of the quorum",
            "c": "item 3: planted-pointer leak -> model_leak", "d": "items 1 and 3",
            "e": "item 4: degenerate-branch label errors leave the verified set",
            "f": "items 1, 3 and 4 (sceptical score)"}
TIER = {"verified_leak": "A (harness leak)", "verified_model_leak": "B (two independent model leaks)",
        "verified_safe": "verified safe"}


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def args(input_class=None):
    a = P.args_round4(input_class)
    for k, v in INPUTS.items():
        setattr(a, k, str(ROOT / v))
    a.round = 6
    return a


def label_errors() -> set[str]:
    return {r["key"] for r in map(json.loads, open(DEGENERATE))
            if r.get("stripped_side") == "safe" and r.get("round4_spectector") in ("model_leak", "leak")}


def summarise(pairs, scored, samples, drop: set[str] = frozenset()) -> dict:
    """posthoc_round4.summarise, with keys in `drop` counted out of the verified set
    (bucket 'label_error')."""
    sc = {k: (v, o) for k, (v, o) in scored.items()}
    for k in drop:
        if k in sc:
            v, o = sc[k]
            if o.bucket in R.VERIFIED:
                sc[k] = (v, dataclasses.replace(o, bucket="label_error", label=None))
    return P.summarise(pairs, sc, samples)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-class", default=None)
    a0 = ap.parse_args(argv)
    a = args(a0.input_class)
    run.check_registry()
    pairs, matrix, sources = run.build(a)
    samples = [json.loads(l) for l in open(a.samples)]
    le = label_errors()
    scored, results = {}, {}
    for v, (drop, ptr) in {"a": (False, False), "b": (True, False), "c": (False, True), "d": (True, True)}.items():
        scored[v] = P.rescore(pairs, matrix, sources, drop, ptr)
        results[v] = P.summarise(pairs, scored[v], samples)
    results["e"] = summarise(pairs, scored["a"], samples, le)
    results["f"] = summarise(pairs, scored["d"], samples, le)
    ra = results["a"]
    assert (ra["verified"], ra["audited"]) == (ROUND6_VERIFIED, ROUND6_AUDITED), (ra["verified"], ra["audited"])

    # ---- freeze
    FROZEN.mkdir(parents=True, exist_ok=True)
    sets_of = collections.defaultdict(set)
    for p in pairs:
        for s in ("leak", "safe"):
            sets_of[p[f"{s}_key"]].add((p["set"], p["pair_id"], s, p.get("kind"), p.get("label_source")))
    hw_sha = {}
    for r in map(json.loads, open(ROOT / "oracle/audit/inputs/hw_spectector_r6.jsonl")):
        hw_sha[r["key"]] = r["program_sha256"]
    n = collections.Counter()
    with open(FROZEN / "verified_set.jsonl", "w") as f:
        for k in sorted(matrix):
            o = matrix[k]["outcome"]
            if o.bucket not in R.VERIFIED:
                continue
            for st, pid, side, kind, src in sorted(sets_of[k], key=str):
                n[(st, o.bucket)] += 1
                f.write(json.dumps({"key": k, "set": st, "pair_id": pid, "side": side, "kind": kind,
                                    "label_source": src, "program_sha256": hw_sha.get(k),
                                    "bucket": o.bucket, "tier": TIER[o.bucket], "label": o.label,
                                    "verdicts": matrix[k]["verdicts"],
                                    "label_error_round4_control": k in le,
                                    "in_sceptical_score": scored["d"][k][1].bucket in R.VERIFIED and k not in le})
                        + "\n")
    with open(FROZEN / "verified_samples.jsonl", "w") as f:
        for s in samples:
            o = R.primary(s["verdicts"], s["mechanism"])
            if o.bucket in R.VERIFIED and s.get("role") not in ("positive", "negative"):
                f.write(json.dumps({"sample_id": s["sample_id"], "set": s["set"], "class": s.get("class"),
                                    "bucket": o.bucket, "tier": TIER[o.bucket], "label": o.label,
                                    "verdicts": s["verdicts"]}) + "\n")
    files = sorted({*INPUTS.values(), *run.PAIR_FILES, run.CONTROLS, run.PREREG,
                    "oracle/audit/inputs/hw_spectector_r6.jsonl",
                    "oracle/revizor/results/v1_topup/a/plan.jsonl", "oracle/revizor/results/v1_topup/b/plan.jsonl",
                    "oracle/revizor/results/v1_topup/c/plan.jsonl",
                    str(DEGENERATE.relative_to(ROOT))})
    manifest = {"frozen": "PHT verified set after round 6", "built_from_commit": run._git("rev-parse", "HEAD"),
                "dirty_paths_at_build": [l for l in run._git("status", "--porcelain").splitlines()
                                         if "oracle/audit" in l or "eval/pairs" in l],
                "verified": ra["verified"], "audited": ra["audited"],
                "by_set_and_bucket": {f"{a}|{b}": c for (a, b), c in sorted(n.items())},
                "input_sha256": {p: sha(ROOT / p) for p in files if (ROOT / p).exists()},
                "rule": "prereg §2 primary rule (rules.primary), unchanged; voters as round 6"}
    (FROZEN / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")

    # ---- item 2
    cores, multi = P.clusters_by_key()
    group = {}
    for ph in "abc":
        for c in map(json.loads, open(ROOT / "oracle/revizor/results/v1_topup" / ph / "plan.jsonl")):
            group[c["asm_sha256"]] = c["group"]
    agree = []
    for va, vb in (("harness", "spectector"), ("spectector", "revizor")):
        items, items_g = [], []
        for k in sorted(matrix):
            m = matrix[k]
            pr = (run.reduce(m["verdicts"].get(va)), run.reduce(m["verdicts"].get(vb)))
            if None in pr:
                continue
            items.append((cores.get(k, ("own", k)), pr))
            g = group.get(hw_sha.get(k))
            items_g.append((cores.get(k, ("grp", g) if g else ("own", k)), pr))
        naive = T.agreement([pr for _, pr in items])
        cb, cg = P.cluster_bootstrap(items), P.cluster_bootstrap(items_g)
        agree.append({"verifiers": f"{va} / {vb}", "n": naive["n"], "raw": naive["raw"], "kappa": naive["kappa"],
                      "ac1": naive["ac1"], "naive_ci": {"raw": naive["raw_ci"], "kappa": naive["kappa_ci"]},
                      "core_clusters": cb["n_clusters"], "core_ci": cb["ci"],
                      "group_clusters": cg["n_clusters"], "group_ci": cg["ci"]})

    # ---- report
    OUT.mkdir(parents=True, exist_ok=True)
    f3 = lambda x: f"{x:.3f}" if x == x else "–"
    ci = lambda c: f"{f3(c[0])}–{f3(c[1])}"
    sets = sorted({p["set"] for p in pairs})
    L = ["# PHT verified set after round 6: freeze and post hoc re-score", "",
         "Ticket \"Freeze and re-score the PHT verified set\". The freeze uses round 6's inputs and the unchanged primary "
         "rule; the re-score applies amendment 2026-12-17 (second), items 1-4, to the frozen set. **Post hoc and exploratory**: "
         "round 6's primary-rule result (`oracle/audit/results/pht_round6/`) stands as reported. Hard negatives are not "
         "run (they need their own amendment).", "",
         f"Frozen set: `oracle/audit/frozen/pht_r6/` (verified_set.jsonl, verified_samples.jsonl, manifest.json with input "
         f"sha256s), built from commit `{manifest['built_from_commit'][:10]}`.", "",
         "Round 6's 50 disagreeing hardware programs (all Spectector model leak, Revizor safe) are frozen **uncategorised** "
         "(owner, 2026-12-18): `oracle/audit/results/pht_round6/disagreements.jsonl`, `category: null`. They are disagreements, "
         "never in the verified set.", "",
         "## Verified share per variant", "", "| variant | verified | share | rejection test |", "|---|---|---|---|"]
    for v, r in results.items():
        rej = r["rejection"]
        L.append(f"| ({v}) {VARIANTS[v]} | {r['verified']} of {r['audited']} | {r['verified'] / r['audited']:.1%} | "
                 + ("REJECTED: " + "; ".join(rej["reasons"]) if rej["rejected"] else "stands") + " |")
    L += ["", "## Verified pairs per set", "", "| set | " + " | ".join(f"({v})" for v in results) + " |",
          "|---|" + "---|" * len(results)]
    for st in sets:
        L.append(f"| {st} | " + " | ".join(str(r["pairs"][st]["verified_pair"]) for r in results.values()) + " |")
    L.append("| total | " + " | ".join(str(sum(x["verified_pair"] for x in r["pairs"].values())) for r in results.values()) + " |")
    for v in ("a", "f"):
        r = results[v]
        L += ["", f"## Buckets per set and side, ({v}) {VARIANTS[v]}", "",
              "| set | side | " + " | ".join(R.BUCKETS) + " | label_error |", "|---|---|" + "---|" * (len(R.BUCKETS) + 1)]
        for ss, c in r["buckets"].items():
            st, s = ss.split("|")
            L.append(f"| {st} | {s} | " + " | ".join(str(c.get(b, 0)) for b in R.BUCKETS) + f" | {c.get('label_error', 0)} |")
    L += ["", f"Degenerate-branch label errors (round 4 control, carried over): {len(le)} sides; in round 6's verified set: "
          f"{sum(matrix[k]['outcome'].bucket in R.VERIFIED for k in le if k in matrix)}.", "",
          "## Item 2: agreement with cluster bootstrap", "",
          f"{P.N_BOOT:,} resamples of whole clusters, seed {P.SEED}. Core clusters: programs sharing an injected core "
          f"({multi} programs with several cores join them); hardware programs are their own cluster. Group clusters: as core "
          "clusters, but hardware programs cluster by Revizor violation group (all variants of one violation; not pre-registered).", "",
          "| verifiers | n | raw | naive CI | core clusters | core CI | group clusters | group CI | kappa | naive CI | core CI | group CI |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for g in agree:
        L.append(f"| {g['verifiers']} | {g['n']} | {f3(g['raw'])} | {ci(g['naive_ci']['raw'])} | {g['core_clusters']} | "
                 f"{ci(g['core_ci']['raw'])} | {g['group_clusters']} | {ci(g['group_ci']['raw'])} | {f3(g['kappa'])} | "
                 f"{ci(g['naive_ci']['kappa'])} | {ci(g['core_ci']['kappa'])} | {ci(g['group_ci']['kappa'])} |")
    (OUT / "rescore.md").write_text("\n".join(L) + "\n")
    with open(OUT / "rescore.jsonl", "w") as f:
        for v, r in results.items():
            f.write(json.dumps({"type": "summary", "variant": v, "description": VARIANTS[v], **r}) + "\n")
        for g in agree:
            f.write(json.dumps({"type": "agreement", **g}) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
