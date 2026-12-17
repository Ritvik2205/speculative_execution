"""Cross-tool agreement audit, round 1: the classes other than PHT.

Ticket "Cross-tool agreement audit on the pairs". Applies
docs/prereg/2026-11-30-agreement-rules.md with amendments 2026-12-05 (both),
2026-12-08 (J1-J3, second, third, fourth) and 2026-12-17 (third). This code is
committed before any Revizor output is joined to the non-PHT pairs (prereg §1).

Mechanism classes (amendment 2026-12-08, fourth; 2026-12-05, item 2):
  L1TF                          pairs and Revizor controls of class L1TF
  stale_data_assist_forwarding  class MDS
  unknown_mechanism             Revizor "V4" programs with no conditional branch
  PHT                           Revizor "V4" programs with one (not this report)
  store_bypass                  the own store-bypass samples (conformance V4-*)
  branch_target_injection       SPECTRE_V2 (Revizor upstream control, conformance V2-*)
  return_misprediction          SPECTRE_RSB (Revizor upstream control, conformance RET-1)
Every class here has Revizor alone (or the harness alone, or Spectector-Combined
alone on the few samples) as its round 1 voter, so tier C is the ceiling.

Inputs:
  pairs     L1TF, MDS and SPECTRE_V4 rows of the audit pair files; only the
            pre-registered sample (class_topup/topup_meta.json) is audited, the
            rest is reported as uncovered (amendment 2026-12-17, third)
  revizor   10-replay verdicts (sources.revizor_cells): the flake re-run's
            SMT-on cells (its own 10 replays) and the class top-up phases s, c
            (3 recorded + 7 new)
  broken    Revizor programs are not broken by construction (CT-SEQ); the own
            samples from the Unicorn broken check
  matrix    the blind-spot matrix: harness verdicts on the store-bypass samples
            (default boot only: the SSBD prctl exists there), Spectector-Combined
            on the V2 / return-misprediction samples, re-judged with J1-J3 where
            its raw output exists

    python3 -m oracle.audit.run_classes --out oracle/audit/results/nonpht_round1 [--interim]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import re
import sys
from pathlib import Path

from oracle.audit import rules as R
from oracle.audit import sources as S
from oracle.audit.run import CONTROLS, PAIR_FILES, PREREG, _git, check_registry

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "oracle" / "revizor" / "scripts"))
import class_topup as CT  # noqa: E402
import flake_rerun as FR  # noqa: E402

CLASSES = CT.CLASSES                        # pair classes audited here
TOPUP = "oracle/revizor/results/class_topup"
FLAKE = "oracle/revizor/results/flake_rerun_261203"
BS = ROOT / "oracle" / "blindspot" / "results"
UNRUN25 = ".scratch/label-verification-replan/assets/25-unrunnable-labels.jsonl"
MECH_ORDER = ("store_bypass", "branch_target_injection", "return_misprediction", "L1TF",
              "stale_data_assist_forwarding", "unknown_mechanism")
BROKEN_MAP = {"not_broken": R.SAFE, "broken": R.BROKEN}

# ----------------------------------------------------------------- class mapping
_LABEL = re.compile(r"^\s*[\w.$@]+:\s*")
_PREFIX = {"lock", "rep", "repe", "repz", "repne", "repnz", "notrack", "bnd", "data16", "addr32"}
_JCC = re.compile(r"^(j(?!mp[a-z]?$)[a-z]+|loop[a-z]*)$")


def has_conditional_branch(text: str) -> bool:
    """True if any instruction is a conditional jump (jcc, jcxz/jecxz/jrcxz, loop*).
    Intel or AT&T; labels may share a line with an instruction (Revizor writes
    `.macro.measurement_start: nop ...`); comments after `#` or `;` are ignored."""
    for line in text.splitlines():
        line = re.split(r"[#;]", line, maxsplit=1)[0]
        while _LABEL.match(line):
            line = _LABEL.sub("", line, 1)
        toks = line.strip().lower().split()
        while toks and toks[0] in _PREFIX:
            toks = toks[1:]
        if not toks or toks[0].startswith("."):
            continue
        if _JCC.match(toks[0]):
            return True
    return False


def mechanism(cls: str, program_text: str | None = None, revizor_program: bool = True) -> str:
    """Registry / pair class -> mechanism class for round 1.

    A Revizor SPECTRE_V4 program is PHT if it has a conditional branch, else
    unknown mechanism (amendment 2026-12-05, item 2). A SPECTRE_V4 sample of our
    own (conformance V4-*) is store bypass by construction."""
    if cls in R.NO_VERIFIER_CLASSES:
        return cls
    if cls == "SPECTRE_V4":
        if not revizor_program:
            return "store_bypass"
        if program_text is None:
            raise ValueError("a Revizor SPECTRE_V4 program needs its text for the branch rule")
        return "PHT" if has_conditional_branch(program_text) else "unknown_mechanism"
    m = {"L1TF": "L1TF", "MDS": "stale_data_assist_forwarding", "SPECTRE_V2": "branch_target_injection",
         "SPECTRE_RSB": "return_misprediction", "SPECTRE_V1": "PHT", "BENIGN": "PHT"}
    if cls not in m:
        raise ValueError(f"no mechanism class for {cls!r}")
    return m[cls]


def combined_vote(mech: str, verdict: str) -> str:
    """Spectector-Combined's vote under amendment 2026-12-08 (fourth): on return
    misprediction (-v 5) it reports model leak only and abstains on safe. The
    branch-target-injection condition (only code with endbr) is applied by the judge."""
    if mech == "return_misprediction" and verdict == R.SAFE:
        return R.ABSTAIN
    return verdict


# ----------------------------------------------------------------- controls and samples
def _archive_text(loc: dict, archive: str) -> str:
    p = Path(archive) / loc["path"]
    data = p.read_bytes()
    if loc.get("sha256") and hashlib.sha256(data).hexdigest() != loc["sha256"]:
        raise SystemExit(f"{p}: sha256 differs from the registry")
    return data.decode(errors="replace")


def _rejudge(row: dict) -> tuple[str, list[str]] | None:
    """Spectector-Combined re-judged from its raw output (J1-J3), for conformance samples."""
    from oracle.audit.samples import rejudge, sid
    c = row["cells"].get("spectector_combined") or {}
    v = c.get("versions")
    if not v or row["set"] != "conformance":
        return None
    return rejudge(f"conformance_combined_v{v}", sid(row["id"]), versions=v)


def control_and_sample_rows(registry: list[dict], matrix: list[dict], cells: dict, archive: str,
                            broken: dict) -> list[dict]:
    """Every non-PHT control of the frozen registry and every non-PHT sample of the
    blind-spot matrix, with its mechanism class and round 1 verdicts."""
    reg = {c["id"]: c for c in registry}
    out, seen = [], set()
    for c in registry:
        m = re.match(r"^revizor/(L1TF|MDS|SPECTRE_V4)/(violation-[\d-]+)/(\w+)$", c["id"])
        if not m:
            continue
        text = _archive_text(c["location"], archive)
        mech = mechanism(c["class"], text)
        v, why = {"broken_check": R.SAFE}, {"broken_check": ["Revizor CT-SEQ program: not broken by construction"]}
        cell = cells.get((m.group(2), m.group(3)))
        if cell:
            v["revizor"], why["revizor"] = cell.verdict, cell.reasons + [f"source: {cell.meta.get('phase')}"]
        out.append({"id": c["id"], "kind": "control", "class": c["class"], "mechanism": mech, "role": c["role"],
                    "conditional_branch": has_conditional_branch(text), "verdicts": v, "reasons": why})
        seen.add(c["id"])
    for row in matrix:
        if row.get("class") not in ("SPECTRE_V4", "SPECTRE_V2", "SPECTRE_RSB", "L1TF", "MDS"):
            continue
        rid = row.get("control_id") or row["id"]
        if rid in seen or row["set"] == "revizor":
            continue
        ctl = reg.get(row.get("control_id") or "")
        role = ctl["role"] if ctl and ctl["role"] in ("positive", "negative") else None
        upstream = row["set"] == "revizor_upstream"
        mech = mechanism(row["class"], revizor_program=upstream)
        v, why = {}, {}
        h = row["cells"].get("harness") or {}
        if h.get("verdict") in R.VERDICTS:     # default boot (SSBD prctl present); harness_mitoff never counts
            v["harness"], why["harness"] = h["verdict"], [h.get("why", ""), "default boot (SSBD prctl available)"]
        sc = row["cells"].get("spectector_combined") or {}
        got = _rejudge(row)
        if got:
            v["spectector_combined"], why["spectector_combined"] = combined_vote(mech, got[0]), got[1] + ["re-judged (J1-J3)"]
        elif sc.get("verdict") in ("leak", "safe", "abstain", "unrunnable"):
            raw = R.MODEL_LEAK if sc["verdict"] == "leak" else sc["verdict"]
            note = ("not run on this program: the matrix's default cell for Revizor programs"
                    if upstream else "matrix cell, no raw output to re-judge")
            v["spectector_combined"], why["spectector_combined"] = combined_vote(mech, raw), [sc.get("why", ""), note]
        if upstream:
            why["revizor"] = ["no vote: its hardware runs (ticket 31) used 4 seeds, not 10 replays of recorded inputs"]
            v["broken_check"] = R.SAFE
        elif row["id"] in broken and broken[row["id"]]["verdict"] in BROKEN_MAP:
            v["broken_check"] = BROKEN_MAP[broken[row["id"]]["verdict"]]
        out.append({"id": rid, "kind": "control" if role else "sample", "class": row["class"], "mechanism": mech,
                    "role": role, "expected": row.get("expected"), "verdicts": v, "reasons": why})
    return out


# ----------------------------------------------------------------- build
def revizor_verdicts(topup: Path, flake: Path, input_class: Path) -> tuple[dict, list]:
    """(group suffix, variant) -> VerdictRecord, from the flake re-run and the top-up;
    and the keys both cover (flake re-run wins; the sampler never plans those)."""
    unrun = ROOT / UNRUN25
    fl = {k: c for k, c in S.revizor_cells(flake, input_class, unrun, phases=("",), recorded=0,
                                           arm="smt_on").items() if c.meta.get("cls") in CLASSES}
    top = S.revizor_cells(topup, input_class, unrun, phases=("s", "c"))
    both = sorted(set(fl) & set(top))
    return {**top, **fl}, both


def build(a):
    check_registry()
    archive = a.archive
    meta = json.load(open(ROOT / TOPUP / "topup_meta.json"))
    sample = {pid: cls for cls, d in meta["per_class"].items() for pid in d["sample_pair_ids"]}
    idx = CT.cell_index(FR.load_cells(archive))
    cells, overlap = revizor_verdicts(ROOT / TOPUP, ROOT / FLAKE, Path(a.input_class))
    pairs = [p for cls in CLASSES for p in S.load_pairs(PAIR_FILES, cls)]
    for p in pairs:
        p["cls"] = next(c for c in CLASSES if p["base"].startswith(c + "::"))
    texts, mech_of = {}, {}
    progs = {}
    for p in pairs:
        if p["label_source"] != "hardware":
            raise SystemExit(f"{p['pair_id']}: non-PHT pair not labelled by hardware")
        g = p["base"].split("::")[1]
        for side, var in zip(("leak", "safe"), p["kind"].split("|")):
            c = idx.get((g, var))
            if c is None:
                raise SystemExit(f"{p['pair_id']} {side}: no archived cell for {(g, var)}")
            k = p[f"{side}_key"]
            if k not in mech_of:
                txt = open(c["asm"].replace(FR.I5_HOME, archive)).read()
                mech_of[k] = mechanism(p["cls"], txt)
            p[f"{side}_cell"] = (g, var)
            progs[k] = c["asm_sha256"]
    matrix = {}
    for p in pairs:
        if p["pair_id"] not in sample:
            continue
        for side in ("leak", "safe"):
            k = p[f"{side}_key"]
            if k in matrix:
                continue
            v = {"broken_check": R.SAFE}
            why = {"broken_check": ["Revizor CT-SEQ program: not broken by construction"]}
            rc = cells.get(p[f"{side}_cell"])
            if rc:
                v["revizor"], why["revizor"] = rc.verdict, rc.reasons + [f"source: {rc.meta.get('phase')}"]
            mech = mech_of[k]
            matrix[k] = {"key": k, "mechanism": mech, "verdicts": v, "reasons": why,
                         "revizor_source": rc.meta.get("phase") if rc else None,
                         "split": rc.meta.get("split") if rc else None,
                         "outcome": R.primary(v, mech) if mech != "PHT" else None}
    registry = json.load(open(ROOT / CONTROLS))["controls"]
    bmatrix = [json.loads(l) for l in open(BS / "matrix.jsonl")]
    broken = {r["id"]: r for r in map(json.loads, open(BS / "broken_check.jsonl"))}
    ctrl = control_and_sample_rows(registry, bmatrix, cells, archive, broken)
    for r in ctrl:
        r["outcome"] = R.primary(r["verdicts"], r["mechanism"])
    # context: flake re-run verdicts on pair programs outside the sample (not labels)
    in_sample = {p[f"{s}_cell"] for p in pairs if p["pair_id"] in sample for s in ("leak", "safe")}
    outside = {p[f"{s}_cell"] for p in pairs if p["pair_id"] not in sample for s in ("leak", "safe")} - in_sample
    context = collections.Counter((idx[c]["cls"], cells[c].verdict) for c in outside if c in cells)
    return {"pairs": pairs, "sample": sample, "meta": meta, "matrix": matrix, "mech_of": mech_of,
            "ctrl": ctrl, "overlap": overlap, "context": context, "outside_programs": len(outside),
            "all_programs": len(progs)}


# ----------------------------------------------------------------- report
UNCOVERED = "uncovered"      # no 10-replay Revizor verdict yet: shown apart from all_abstain


def _bucket_table(rows, key):
    cols = R.BUCKETS + (UNCOVERED,)
    by = collections.defaultdict(collections.Counter)
    for k, b in rows:
        by[k][b] += 1
    L = ["| " + key + " | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for k, c in sorted(by.items()):
        L.append(f"| {k} | " + " | ".join(str(c[b]) for b in cols) + " |")
    return L


def _shown_bucket(m) -> str:
    return m["outcome"].bucket if "revizor" in m["verdicts"] else UNCOVERED


def report(a, B) -> str:
    pairs, matrix, meta, sample = B["pairs"], B["matrix"], B["meta"], B["sample"]
    head = "INTERIM (pre-top-up snapshot): " if a.interim else ""
    L = [f"# {head}Cross-tool agreement audit, round 1: classes other than PHT", ""]
    if a.interim:
        L += ["**Interim.** Written before any class top-up run: the only 10-replay Revizor data are the "
              "flake re-run's SMT-on cells. Every number below changes when phases s and c complete. "
              "Not the round 1 result.", ""]
    L += [f"Pre-registration: `{PREREG}` at commit `{_git('log', '-1', '--format=%H', '--', PREREG)}` "
          "(amendments 2026-12-05, 2026-12-08 J1-J3, second, third, fourth, 2026-12-17 third); "
          f"audit code at `{_git('rev-parse', 'HEAD')}` (dirty files under oracle/audit: "
          f"{len(_git('status', '--porcelain', 'oracle/audit').splitlines())}).",
          f"Control registry `{CONTROLS}` checked against the frozen sha256.",
          f"Sample: seed {meta['seed']}, {meta['sample_pairs_per_class']} pairs per class, stratified by pair file "
          "and kind (`oracle/revizor/results/class_topup/topup_meta.json`). Pairs outside the sample are uncovered.",
          ""]
    # class mapping
    mc = collections.Counter((p["cls"], B["mech_of"][p[f"{s}_key"]]) for p in pairs for s in ("leak", "safe"))
    progs = collections.Counter()
    for k, m in B["mech_of"].items():
        progs[m] += 1
    L += ["## Class mapping", "", "| pair class | mechanism class | pair sides | distinct programs (sequence key) |",
          "|---|---|---|---|"]
    for (cls, m), n in sorted(mc.items()):
        L.append(f"| {cls} | {m} | {n} | "
                 f"{len({p[f'{s}_key'] for p in pairs if p['cls'] == cls for s in ('leak', 'safe') if B['mech_of'][p[f'{s}_key']] == m})} |")
    v4 = [k for p in pairs if p["cls"] == "SPECTRE_V4" for k in (p["leak_key"], p["safe_key"])]
    L += ["", f"SPECTRE_V4 pair programs with a conditional branch (read from the archived `program.asm`): "
          f"{sum(B['mech_of'][k] == 'PHT' for k in set(v4))} of {len(set(v4))}. Those would be PHT and leave this report.",
          "", "No pair of class SPECTRE_V2, SPECTRE_RSB, RETBLEED, BHI or INCEPTION exists in the audit pair files; "
          "branch target injection and return misprediction have controls and samples only.", ""]
    if B["overlap"]:
        L += [f"Programs with 10 replays in both the flake re-run and the top-up: {len(B['overlap'])} "
              "(the flake re-run's verdict is used).", ""]
    for cls in CLASSES:
        cp = [p for p in pairs if p["cls"] == cls]
        sp = [p for p in cp if p["pair_id"] in sample]
        mechs = sorted({B["mech_of"][p[f"{s}_key"]] for p in cp for s in ("leak", "safe")})
        keys = {p[f"{s}_key"] for p in sp for s in ("leak", "safe")}
        ms = [matrix[k] for k in keys if matrix[k]["outcome"] is not None]
        d = meta["per_class"][cls]
        L += [f"## {cls} → {', '.join(mechs)}", "",
              f"Population {len(cp)} pairs; sample {len(sp)} pairs, {len(keys)} programs (sequence keys); "
              f"{len(cp) - len(sp)} pairs outside the sample are uncovered.",
              f"Sampler record: {d['sample_programs']} archived programs, {d['covered_by_flake_rerun']} already "
              f"with 10 SMT-on replays in the flake re-run, {d['new_programs_phase_s']} in phase s.", ""]
        cov = collections.Counter((m["revizor_source"] or "uncovered", m["verdicts"].get("revizor", "–")) for m in ms)
        L += ["### Coverage (Revizor, 10 replays)", "", "| source | verdict | programs |", "|---|---|---|"]
        L += [f"| {s} | {v} | {n} |" for (s, v), n in sorted(cov.items())]
        L += ["", "### Buckets per pair kind and side (primary rule)", ""]
        L += _bucket_table([(f"{p['kind']} / {s}", _shown_bucket(matrix[p[f'{s}_key']]))
                            for p in sp for s in ("leak", "safe")], "kind / side")
        L += ["", f"`{UNCOVERED}`: no 10-replay Revizor verdict yet (the primary rule would put it in all_abstain)."]
        pc = collections.Counter()
        for p in sp:
            lo, so = matrix[p["leak_key"]]["outcome"], matrix[p["safe_key"]]["outcome"]
            tier_c = (lo.bucket == R.B_SINGLE and lo.label == "leak" and so.bucket == R.B_SINGLE and so.label == "safe")
            pc[(p["kind"], R.pair(lo, so), tier_c)] += 1
        L += ["", "### Pairs", "", "| kind | verified pairs | not verified | of which both sides tier C, leak / safe |",
              "|---|---|---|---|"]
        for kind in sorted({p["kind"] for p in sp}):
            L.append(f"| {kind} | {pc[(kind, 'verified_pair', False)] + pc[(kind, 'verified_pair', True)]} | "
                     f"{pc[(kind, 'not_verified', False)] + pc[(kind, 'not_verified', True)]} | "
                     f"{pc[(kind, 'not_verified', True)] + pc[(kind, 'verified_pair', True)]} |")
        L += ["", "### Transition from old label (sampled pair sides)", "",
              "| rule | old | new: leak | new: safe | new: none |", "|---|---|---|---|---|"]
        for rule in ["primary"] + list(R.COMPARISON):
            t = collections.Counter()
            for p in sp:
                for s in ("leak", "safe"):
                    m = matrix[p[f"{s}_key"]]
                    new = m["outcome"].label if rule == "primary" else R.COMPARISON[rule](m["verdicts"], m["mechanism"])
                    t[(s, new if new in ("leak", "safe") else None)] += 1
            for s in ("leak", "safe"):
                L.append(f"| {rule} | {s} | {t[(s, 'leak')]} | {t[(s, 'safe')]} | {t[(s, None)]} |")
        sp_ = collections.Counter(m["split"] for m in ms if m["verdicts"].get("revizor") == R.FLAKY)
        L += ["", "### Flaky split distribution (k of 10 replays violated)", "",
              " · ".join(f"{k}/10: {sp_[k]}" for k in range(1, 10)), "",
              "Pairwise agreement, 2×2 tables and Krippendorff's alpha: undefined. Revizor is the only round 1 voter "
              "on these programs, so no program is co-adjudicated.",
              f"Disagreements: {sum(m['outcome'].bucket == R.B_DISAGREE for m in ms)}.", ""]
    ctx = B["context"]
    L += ["## Outside the sample", "",
          f"{B['outside_programs']} pair programs are outside the sample and uncovered in round 1. "
          "The flake re-run has 10 SMT-on replays for some of them; shown as context only, never as labels:", "",
          "| class | flake re-run verdict | programs |", "|---|---|---|"]
    L += [f"| {c} | {v} | {n} |" for (c, v), n in sorted(ctx.items())] or ["| – | – | 0 |"]
    # controls
    ctrl = [r for r in B["ctrl"] if r["kind"] == "control"]
    rows = [(r["mechanism"], r["role"], r["outcome"]) for r in ctrl if r["role"] in ("positive", "negative")]
    L += ["", "## Controls (amendment 2026-12-08, second: per-class demotion, no rejection outside PHT)", "",
          "| control | registry class | mechanism | role | verdicts | bucket | outcome |", "|---|---|---|---|---|---|---|"]
    for r in sorted(ctrl, key=lambda r: (MECH_ORDER.index(r["mechanism"]) if r["mechanism"] in MECH_ORDER else 99, r["id"])):
        vs = ", ".join(f"{k}={v}" for k, v in sorted(r["verdicts"].items()) if k != "broken_check") or "none"
        oc = R.control_outcome(r["role"], r["outcome"]) if r["role"] in ("positive", "negative") else "–"
        if r["role"] == "negative" and r["outcome"].label is None:
            oc += " (no vote)"
        L.append(f"| {r['id']} | {r['class']} | {r['mechanism']} | {r['role']} | {vs} | {r['outcome'].bucket} | {oc} |")
    oc = collections.Counter((m, r, R.control_outcome(r, o)) for m, r, o in rows)
    novote = collections.Counter((m, r) for m, r, o in rows if r == "negative" and o.label is None)
    L += ["", "| mechanism | role | ok | of which negative with no label (no vote) | missed | uncovered | false leak |",
          "|---|---|---|---|---|---|---|"]
    for m, r in sorted({(m, r) for m, r, _ in rows}, key=lambda x: (MECH_ORDER.index(x[0]) if x[0] in MECH_ORDER else 99, x[1])):
        L.append(f"| {m} | {r} | {oc[(m, r, 'ok')]} | {novote[(m, r)] if r == 'negative' else '–'} | "
                 f"{oc[(m, r, 'missed')]} | {oc[(m, r, 'uncovered')]} | {oc[(m, r, 'false_leak')]} |")
    demoted = R.rejection([x for x in rows if x[0] != "PHT"], 1.0)["demoted_classes"]
    L += ["", f"Demoted classes (a missed positive or a negative labelled leak): {', '.join(demoted) or 'none'}. "
          "Rejection of the primary rule is evaluated on PHT only (PHT round 1).",
          "Revizor upstream `spectre_v2` / `spectre_ret` controls: Revizor has no vote (its hardware runs in "
          "ticket 31 used 4 seeds, not 10 replays of recorded inputs); Spectector-Combined was not run on them "
          "(the matrix's abstain is its default cell for Revizor programs). They are uncovered.",
          "Spectector-Combined is shown on the store-bypass rows as context: it is not a round 1 voter on store "
          "bypass (amendment 2026-12-08, fourth), so the primary rule ignores it there."]
    # separately judged samples
    smp = [r for r in B["ctrl"] if r["kind"] == "sample"]
    if smp:
        L += ["", "## Separately judged samples (blind-spot matrix, not controls)", "",
              "| sample | mechanism | expected | verdicts | bucket |", "|---|---|---|---|---|"]
        for r in sorted(smp, key=lambda r: r["id"]):
            vs = ", ".join(f"{k}={v}" for k, v in sorted(r["verdicts"].items()) if k != "broken_check") or "none"
            L.append(f"| {r['id']} | {r['mechanism']} | {r.get('expected')} | {vs} | {r['outcome'].bucket} |")
    L += ["", "## Unverified classes", "",
          "RETBLEED, BHI and INCEPTION: no row of these classes exists in the audit pair files "
          f"({', '.join(Path(f).name for f in PAIR_FILES)}); nothing to report."]
    # predictions
    v4sides = [matrix[p[f"{s}_key"]] for p in pairs if p["cls"] == "SPECTRE_V4" and p["pair_id"] in sample
               for s in ("leak", "safe")]
    true_sb = sum(m["mechanism"] == "store_bypass" and m["outcome"] is not None and m["outcome"].bucket in (R.B_LEAK, R.B_MODEL_LEAK)
                  for m in v4sides)
    rv = [m["verdicts"]["revizor"] for m in matrix.values() if "revizor" in m["verdicts"]]
    L += ["", "## Predictions (section 7)", "", "| quantity | prediction | measured |", "|---|---|---|",
          f"| Current \"V4\" rows verified as true store bypass | 0 | {true_sb} (all {len(set(v4))} \"V4\" pair programs "
          f"are class {', '.join(sorted({B['mech_of'][k] for k in v4}))}; none is store bypass, so none can be verified as one) |",
          f"| Flaky share | < 5% | " + (f"{rv.count(R.FLAKY)} of {len(rv)} sampled programs with 10 replays" if rv else "–") + " |",
          "| V1 agreement, Spectector abstain share, fenced twins verified safe | – | PHT only, not this report |"]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--interim", action="store_true", help="title the report as a pre-top-up snapshot")
    ap.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    ap.add_argument("--input-class", default=str(Path.home() / "specexec-archive/audit25/input_class.json"))
    a = ap.parse_args(argv)
    B = build(a)
    text = report(a, B)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "matrix.jsonl", "w") as f:
        for p in B["pairs"]:
            if p["pair_id"] not in B["sample"]:
                continue
            for s in ("leak", "safe"):
                m = B["matrix"][p[f"{s}_key"]]
                o = m["outcome"]
                f.write(json.dumps({"pair_id": p["pair_id"], "class": p["cls"], "mechanism": m["mechanism"],
                                    "file": p["file"], "set": p["set"], "kind": p["kind"], "side": s,
                                    "key": m["key"], "verdicts": m["verdicts"], "reasons": m["reasons"],
                                    "covered": "revizor" in m["verdicts"],
                                    "bucket": o.bucket if o else None, "label": o.label if o else None,
                                    "flags": o.flags if o else []}) + "\n")
        for r in B["ctrl"]:
            o = r["outcome"]
            f.write(json.dumps({"sample_id": r["id"], "kind": r["kind"], "class": r["class"],
                                "mechanism": r["mechanism"], "role": r["role"], "verdicts": r["verdicts"],
                                "reasons": r["reasons"], "bucket": o.bucket, "label": o.label, "flags": o.flags,
                                "control_outcome": R.control_outcome(r["role"], o)
                                if r["role"] in ("positive", "negative") else None}) + "\n")
    (out / "report.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
