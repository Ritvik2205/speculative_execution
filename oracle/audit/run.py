"""Cross-tool agreement audit, round 1: PHT.

Ticket "Cross-tool agreement audit, round 1: PHT". Applies
docs/prereg/2026-11-30-agreement-rules.md with amendments 2026-12-05 (both) and
2026-12-08 (J1-J3, second, third, fourth, fifth). This code is committed before
any verifier output is joined to the pairs (prereg section 1).

Inputs (each optional; a missing verifier is simply absent from the vote):
  pairs       V1 rows of pairs_hw, pool 2, pairs_injected, v2 injected, pairs_linux
  revizor     the top-up plans and runs (oracle/revizor/results/v1_topup/{a,b})
  spectector  --spectector JSONL {key, verdict, reasons, verifier_version}
  harness     --harness JSONL {key, verdict, reasons, verifier_version}
  broken      Revizor programs by construction; --emulator JSONL {key, broken}
  samples     --samples JSONL {sample_id, mechanism, role, verdicts:{verifier: verdict}}
              the separately judged PHT samples and controls (Kocher, conformance, FastSpec)

    python3 -m oracle.audit.run --out oracle/audit/results/pht_round1 [--phase a]
"""
from __future__ import annotations

import argparse
import collections
import json
import subprocess
from pathlib import Path

from oracle.audit import rules as R
from oracle.audit import sources as S
from oracle.audit import stats as T

ROOT = Path(__file__).resolve().parents[2]
PREREG = "docs/prereg/2026-11-30-agreement-rules.md"
PAIR_FILES = ["eval/pairs/data/pairs_hw.jsonl", "eval/pairs/data/pool2/pairs_hw_pool2.jsonl",
              "eval/pairs/data/pairs_injected.jsonl", "eval/pairs/data/v2/pairs_injected2_train.jsonl",
              "eval/pairs/data/v2/pairs_injected2_val.jsonl", "eval/pairs/data/v2/pairs_injected2_test.jsonl",
              "eval/pairs/data/pairs_linux.jsonl"]
MECH = "PHT"
CONTROLS = "oracle/controls/controls.json"
CONTROLS_SHA256 = "3d214ddf6e21d3a734ea3139a6523065b1a762e3602cc48694ed7a03cd28e81b"   # amendment 2026-12-13 (second), item 6: own/PP-* appended (c50f737a7)


def check_registry():
    import hashlib
    h = hashlib.sha256((ROOT / CONTROLS).read_bytes()).hexdigest()
    if h != CONTROLS_SHA256:
        raise SystemExit(f"{CONTROLS} sha256 {h} is not the frozen {CONTROLS_SHA256}")


def _git(*a):
    try:
        return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


def reduce(v: str | None) -> str | None:
    return "leak" if v in R.LEAKY else "safe" if v == R.SAFE else None


def build(a):
    pairs = S.load_pairs(PAIR_FILES)
    if a.phase:
        meta = json.load(open(ROOT / "oracle/revizor/results/v1_topup/topup_meta.json"))
        keep = set(meta["sample_pair_ids"]) if a.phase == "a" else None
        if keep is not None:
            pairs = [p for p in pairs if p["label_source"] != "hardware" or p["pair_id"] in keep]
    rev = S.revizor_topup(ROOT / "oracle/revizor/results/v1_topup", pairs,
                          Path(a.input_class), ROOT / ".scratch/label-verification-replan/assets/25-unrunnable-labels.jsonl")
    spec = S.spectector_results(Path(a.spectector)) if a.spectector else {}
    harn = S.harness_results(Path(a.harness)) if a.harness else {}
    brk = S.broken_check(pairs, Path(a.emulator) if a.emulator else None)
    sources = {"revizor": rev, "spectector": spec, "harness": harn, "broken_check": brk}
    keys = {p[f"{s}_key"] for p in pairs for s in ("leak", "safe")}
    matrix = {}
    for k in keys:
        verdicts = {v: src[k].verdict for v, src in sources.items() if k in src}
        matrix[k] = {"key": k, "verdicts": verdicts,
                     "reasons": {v: src[k].reasons for v, src in sources.items() if k in src},
                     "outcome": R.primary(verdicts, MECH)}
    return pairs, matrix, sources


def report(a, pairs, matrix, sources, samples):
    L = [f"# Cross-tool agreement audit, round {getattr(a, 'round', 1)}: PHT", "",
         f"Pre-registration: `{PREREG}` at commit `{_git('log', '-1', '--format=%H', '--', PREREG)}`; "
         f"audit code at `{_git('rev-parse', 'HEAD')}` (dirty files: {len(_git('status', '--porcelain', 'oracle/audit').splitlines())}).",
         f"Revizor top-up phase reported: {a.phase or 'all'}.", ""]
    # coverage per verifier
    L += ["## Coverage", "", "| verifier | programs with a verdict | " + " | ".join(R.VERDICTS) + " |",
          "|---|---|" + "---|" * len(R.VERDICTS)]
    for v, src in sources.items():
        c = collections.Counter(src[k].verdict for k in matrix if k in src)
        L.append(f"| {v} | {sum(c.values())} of {len(matrix)} | " + " | ".join(str(c[x]) for x in R.VERDICTS) + " |")
    # buckets per pair set and side
    L += ["", "## Buckets per pair set and side (primary rule)", "",
          "| set | side | " + " | ".join(R.BUCKETS) + " |", "|---|---|" + "---|" * len(R.BUCKETS)]
    by = collections.defaultdict(collections.Counter)
    for p in pairs:
        for s in ("leak", "safe"):
            by[(p["set"], s)][matrix[p[f"{s}_key"]]["outcome"].bucket] += 1
    for (st, s), c in sorted(by.items()):
        L.append(f"| {st} | {s} | " + " | ".join(str(c[b]) for b in R.BUCKETS) + " |")
    # pairs
    pc = collections.Counter()
    for p in pairs:
        pc[(p["set"], R.pair(matrix[p["leak_key"]]["outcome"], matrix[p["safe_key"]]["outcome"]))] += 1
    L += ["", "## Pairs", "", "| set | verified pairs | not verified |", "|---|---|---|"]
    for st in sorted({p["set"] for p in pairs}):
        L.append(f"| {st} | {pc[(st, 'verified_pair')]} | {pc[(st, 'not_verified')]} |")
    # transitions: old label (leak side = leak, safe side = safe) -> new, per rule
    L += ["", "## Transition from old label", "", "| rule | old | new: leak | new: safe | new: none |", "|---|---|---|---|---|"]
    for rule in ["primary"] + list(R.COMPARISON):
        t = collections.Counter()
        for p in pairs:
            for s in ("leak", "safe"):
                m = matrix[p[f"{s}_key"]]
                new = m["outcome"].label if rule == "primary" else R.COMPARISON[rule](m["verdicts"], MECH)
                t[(s, new if new in ("leak", "safe") else None)] += 1
        for s in ("leak", "safe"):
            L.append(f"| {rule} | {s} | {t[(s, 'leak')]} | {t[(s, 'safe')]} | {t[(s, None)]} |")
    # pairwise agreement and 2x2
    L += ["", "## Pairwise agreement (co-adjudicated programs only)", "",
          "| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |",
          "|---|---|---|---|---|---|---|---|---|"]
    vs = ["harness", "spectector", "revizor"]
    for i in range(len(vs)):
        for j in range(i + 1, len(vs)):
            pr = [(reduce(m["verdicts"].get(vs[i])), reduce(m["verdicts"].get(vs[j]))) for m in matrix.values()]
            ag = T.agreement(pr)
            co = collections.Counter(x for x in pr if None not in x)
            f = lambda v, ci: f"{v:.3f} ({ci[0]:.3f}–{ci[1]:.3f})" if v == v else "–"
            L.append(f"| {vs[i]} / {vs[j]} | {ag['n']} | {f(ag['raw'], ag['raw_ci'])} | {f(ag['kappa'], ag['kappa_ci'])} | "
                     f"{f(ag['ac1'], ag['ac1_ci'])} | {co[('leak', 'leak')]} | {co[('leak', 'safe')]} | {co[('safe', 'leak')]} | {co[('safe', 'safe')]} |")
    alpha = T.krippendorff_alpha_nominal([[reduce(d) for v, d in m["verdicts"].items() if v in vs and reduce(d)]
                                          for m in matrix.values()])
    L += ["", f"Krippendorff's alpha (nominal, secondary): {alpha:.3f}" if alpha == alpha else
          "Krippendorff's alpha (nominal, secondary): undefined (no program has two voters)"]
    # flaky split distribution
    sp = collections.Counter(sources["revizor"][k].meta.get("split") for k in matrix
                             if k in sources["revizor"] and sources["revizor"][k].verdict == R.FLAKY)
    L += ["", "## Flaky split distribution (Revizor, k of 10 replays violated)", "",
          " · ".join(f"{k}/10: {sp[k]}" for k in range(1, 10))]
    # disagreements, to be categorised by hand
    dis = [m for m in matrix.values() if m["outcome"].bucket == R.B_DISAGREE]
    L += ["", f"## Disagreements: {len(dis)} programs", "",
          "Each is read by hand and put in one category (tool blind spot, translation error, flake, "
          "genuine boundary case) in `disagreements.jsonl`, without seeing any detector's prediction."]
    # samples and controls
    rej = None
    if samples:
        L += ["", "## Separately judged PHT samples (Kocher, conformance suite, FastSpec)", "",
              "| role | " + " | ".join(R.BUCKETS) + " |", "|---|" + "---|" * len(R.BUCKETS)]
        sc = collections.defaultdict(collections.Counter)
        ctrl = []
        for s in samples:
            o = R.primary(s["verdicts"], s["mechanism"])
            s["outcome"] = o
            sc[s.get("role") or "sample"][o.bucket] += 1
            if s.get("role") in ("positive", "negative"):
                ctrl.append((s["mechanism"], s["role"], o))
        for role, c in sorted(sc.items()):
            L.append(f"| {role} | " + " | ".join(str(c[b]) for b in R.BUCKETS) + " |")
        audited = [m for m in matrix.values()] + [s for s in samples if not s.get("role") in ("positive", "negative")]
        ver = sum((m["outcome"].bucket in R.VERIFIED) for m in audited)
        rej = R.rejection(ctrl, ver / len(audited) if audited else 0.0)
        oc = collections.Counter((m, r, R.control_outcome(r, o)) for m, r, o in ctrl)
        L += ["", "## Controls and the rejection test (amendment 2026-12-08, second)", "",
              "| class | role | ok | missed | uncovered | false leak |", "|---|---|---|---|---|---|"]
        for m, r in sorted({(m, r) for m, r, _ in ctrl}):
            L.append(f"| {m} | {r} | {oc[(m, r, 'ok')]} | {oc[(m, r, 'missed')]} | {oc[(m, r, 'uncovered')]} | {oc[(m, r, 'false_leak')]} |")
        L += ["", f"Verified share of audited V1 programs and samples: {ver} of {len(audited)}.",
              f"**Primary rule {'REJECTED' if rej['rejected'] else 'stands'}.** " + "; ".join(rej["reasons"]),
              f"Demoted classes: {', '.join(rej['demoted_classes']) or 'none'}."]
    # predictions
    pr = [(reduce(m["verdicts"].get("spectector")), reduce(m["verdicts"].get("revizor"))) for m in matrix.values()]
    co = [x for x in pr if None not in x]
    hw_keys = {p[f"{s}_key"] for p in pairs if p["label_source"] == "hardware" for s in ("leak", "safe")}
    sab = [sources["spectector"][k].verdict for k in hw_keys if k in sources["spectector"]]
    fence_twins = [p for p in pairs if p["kind"].split("|")[-1] in ("fence_all", "fence")]
    fv = sum(matrix[p["safe_key"]]["outcome"].bucket == R.B_SAFE for p in fence_twins)
    revv = [sources["revizor"][k].verdict for k in matrix if k in sources["revizor"]]
    if samples:
        neg = [s for s in samples if s.get("role") == "negative" and "spectector" in s["verdicts"]]
        fa = [s for s in neg if s["verdicts"]["spectector"] in R.LEAKY]
        voted = [s for s in neg if s["verdicts"]["spectector"] in R.VOTED]
        L += ["", "Spectector default-policy false alarms (ticket \"Spectector judge amendments\"): "
              f"{len(fa)} of {len(voted)} negative controls it voted on are model leak"
              + (f" ({', '.join(s['sample_id'] for s in fa)})." if fa else ".")]
    L += ["", "## Predictions (section 7)", "", "| quantity | prediction | measured |", "|---|---|---|",
          f"| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | "
          f"{(T.raw(co) * 100):.1f}% of {len(co)}" if co else "| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | no co-adjudicated program |",
          f"| Spectector abstain share on `pairs_hw` | ≥ 30% | " +
          (f"{sum(v in (R.ABSTAIN, R.UNRUNNABLE) for v in sab)} of {len(sab)}" if sab else "Spectector not run on them") + " |",
          "| Current \"V4\" rows verified as true store bypass | 0 | not in this round (PHT) |",
          f"| Safe twins with an interior fence verified safe | ≥ 90% | {fv} of {len(fence_twins)} |",
          f"| Flaky share | < 5% | " + (f"{revv.count(R.FLAKY)} of {len(revv)} Revizor programs" if revv else "–") + " |"]
    return "\n".join(L) + "\n", rej


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--phase", choices=["a", "b"], help="report only the top-up's phase a sample (a)")
    ap.add_argument("--spectector")
    ap.add_argument("--harness")
    ap.add_argument("--emulator")
    ap.add_argument("--samples")
    ap.add_argument("--round", type=int, default=1, help="round number for the report title")
    ap.add_argument("--input-class", default=str(Path.home() / "specexec-archive/audit25/input_class.json"))
    a = ap.parse_args(argv)
    check_registry()
    pairs, matrix, sources = build(a)
    samples = [json.loads(l) for l in open(a.samples)] if a.samples else []
    text, rej = report(a, pairs, matrix, sources, samples)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "matrix.jsonl", "w") as f:
        for p in pairs:
            for s in ("leak", "safe"):
                m = matrix[p[f"{s}_key"]]
                f.write(json.dumps({"pair_id": p["pair_id"], "set": p["set"], "kind": p["kind"], "side": s,
                                    "key": m["key"], "verdicts": m["verdicts"], "reasons": m["reasons"],
                                    "bucket": m["outcome"].bucket, "label": m["outcome"].label,
                                    "flags": m["outcome"].flags}) + "\n")
    (out / "report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
