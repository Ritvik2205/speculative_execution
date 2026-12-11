"""The separately judged PHT samples and controls for round 1, as audit input.

Samples: every PHT-relevant row of the blind-spot matrix (oracle/blindspot/
results/matrix.jsonl): Kocher's 150 examples, the conformance suite's V1 and
benign samples, and the Revizor V1 control programs.

Verdicts:
  harness       the contract front end's validation run (harness_default.jsonl),
                passed through.
  spectector    re-judged now from Spectector's raw outputs in
                oracle/build/translate/<batch>/ with the current judge (rules
                J1-J3). Kocher uses the Spectector paper's configurations (their
                declared public-inputs policy, J3); the conformance suite uses
                the default policy; L-1 and L-2 use their 3600 s runs.
  broken_check  the Unicorn differential check (broken_check.jsonl).
  revizor       the control programs' 10-replay verdicts from the V1 top-up
                (phases a, b, c; oracle.audit.sources.revizor_cells); absent
                (uncovered) until a program has all 10 (amendment 2026-12-08, third).

Role (positive / negative) comes from the frozen control registry
(oracle/controls/controls.json) via the matrix's control_id.

    python3 -m oracle.audit.samples > oracle/audit/inputs/pht_samples.jsonl

Round 2 (prereg amendment 2026-12-11): --hw-spectector adds Spectector's vote on
the Revizor control programs from oracle/audit/inputs/hw_spectector.jsonl,
matched through the top-up plans by program sha256.

    python3 -m oracle.audit.samples --hw-spectector oracle/audit/inputs/hw_spectector.jsonl \
        > oracle/audit/inputs/pht_samples_round2.jsonl
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from oracle.translate.spectector_verdict import LEAK, judge, judge_unfinished, parse_stats

ROOT = Path(__file__).resolve().parents[2]
BS = ROOT / "oracle" / "blindspot" / "results"
BUILD = ROOT / "oracle" / "build" / "translate"
MECH = {"SPECTRE_V1": "PHT", "BENIGN": "PHT"}
BROKEN = {"not_broken": "safe", "broken": "broken"}


def sid(i: str) -> str:
    return re.sub(r"\W", "_", i.split("/", 1)[-1] if i.startswith("conformance/") else i)


def rejudge(batch: str, s: str, versions=None) -> tuple[str, list[str]] | None:
    d = BUILD / batch
    rc_f, out_f, js_f, src_f = (d / f"{s}.rc", d / f"{s}.out", d / f"{s}.json", d / f"{s}.s")
    if not rc_f.exists():
        return None
    rc = rc_f.read_text().strip()
    out = out_f.read_text(errors="replace") if out_f.exists() else ""
    if rc != "0" or not js_f.exists():
        j = judge_unfinished(out, rc, versions=versions)
    else:
        text = src_f.read_text() if src_f.exists() else ""
        j = judge(parse_stats(js_f.read_text()), out, versions=versions, program_text=text)
    return ("model_leak" if j.verdict == LEAK else j.verdict), j.reasons


def hw_spectector_cells(path: Path) -> dict:
    """(violation group, variant) -> (verdict, reasons) from the round 2 hardware-program run."""
    by_sha = {r["program_sha256"]: r for r in map(json.loads, open(path))}
    out = {}
    for ph in "abc":
        f = ROOT / "oracle/revizor/results/v1_topup" / ph / "plan.jsonl"
        for c in map(json.loads, open(f)):
            r = by_sha.get(c["asm_sha256"])
            if r:
                out[(c["group"].split("_")[-1], c["variant"])] = (r["verdict"], r["reasons"])
    return out


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--hw-spectector")
    a = ap.parse_args(argv)
    hw = hw_spectector_cells(Path(a.hw_spectector)) if a.hw_spectector else {}
    controls = {c["id"]: c for c in json.load(open(ROOT / "oracle/controls/controls.json"))["controls"]}
    harness = {r["id"]: r for r in map(json.loads, open(BS / "harness_default.jsonl"))}
    broken = {r["id"]: r for r in map(json.loads, open(BS / "broken_check.jsonl"))}
    from oracle.audit.sources import revizor_cells
    rev = revizor_cells(ROOT / "oracle/revizor/results/v1_topup",
                        Path.home() / "specexec-archive/audit25/input_class.json",
                        ROOT / ".scratch/label-verification-replan/assets/25-unrunnable-labels.jsonl")
    n = 0
    for row in map(json.loads, open(BS / "matrix.jsonl")):
        mech = MECH.get(row.get("class"))
        if mech is None:
            continue
        v, reasons = {}, {}
        if row["id"] in harness and harness[row["id"]]["verdict"] != "not_run":   # not run = no vote
            v["harness"] = harness[row["id"]]["verdict"]
            reasons["harness"] = [harness[row["id"]].get("reason", "")]
        if row["set"] == "kocher":
            got = rejudge("kocher", sid(row["id"]))
        elif row["set"] == "conformance":
            s = sid(row["id"])
            got = rejudge("conformance_upstream_long", s) or rejudge("conf_upstream", s)
        else:
            got = None
        if got:
            v["spectector"], reasons["spectector"] = got
        if row["id"] in broken and broken[row["id"]]["verdict"] in BROKEN:
            v["broken_check"] = BROKEN[broken[row["id"]]["verdict"]]
        if row["set"] == "revizor":                     # revizor/<CLS>/<violation-...>/<variant>
            _, _, grp, var = row["id"].split("/")
            if (grp, var) in rev:
                v["revizor"], reasons["revizor"] = rev[(grp, var)].verdict, rev[(grp, var)].reasons
            if (grp, var) in hw and hw[(grp, var)][0] != "not_run":
                v["spectector"], reasons["spectector"] = hw[(grp, var)]
            if row["class"] in MECH:
                v.setdefault("broken_check", "safe")    # CT-SEQ: not broken by construction
        c = controls.get(row.get("control_id") or "")
        role = c["role"] if c and c["role"] in ("positive", "negative") else None
        print(json.dumps({"sample_id": row["id"], "set": row["set"], "class": row["class"],
                          "mechanism": mech, "role": role, "expected": row.get("expected"),
                          "verdicts": v, "reasons": reasons}))
        n += 1
    # FastSpec's released V1 gadgets: harness-judged, not in the matrix or the control registry
    # (ticket "FastSpec released-gadget audit"). Ids and verdicts only.
    for i, h in harness.items():
        if not i.startswith("fastspec/"):
            continue
        v = {"harness": h["verdict"]}
        if i in broken and broken[i]["verdict"] in BROKEN:
            v["broken_check"] = BROKEN[broken[i]["verdict"]]
        print(json.dumps({"sample_id": i, "set": "fastspec", "class": "SPECTRE_V1", "mechanism": "PHT",
                          "role": None, "expected": "leak", "verdicts": v,
                          "reasons": {"harness": [h.get("reason", "")] + h.get("flags", [])}}))
        n += 1
    print(f"{n} PHT samples", file=sys.stderr)


if __name__ == "__main__":
    main()
