"""PHT round 4 inputs and report addendum: the planted-pointer front end as the harness voter.

Amendment 2026-12-13 (second), item 8, and 2026-12-17. The front end's program verdicts enter
the audit as the `harness` voter (hardware, independent of the labels). Only transmit kinds whose
gate passed vote: a kind that failed is absent from the vote, exactly as an unrun verifier.

    python3 -m oracle.audit.pointer_round4 inputs     # writes the two round 4 input files
    python3 -m oracle.audit.pointer_round4 addendum   # appends lift coverage and the gate to the report
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "oracle/harness/pointer/results/run_261217_152924"
LIFT = ROOT / "oracle/harness/pointer/results/injected_lift.jsonl"
INPUTS = ROOT / "oracle/audit/inputs"
OUT = ROOT / "oracle/audit/results/pht_round4"
VOTING = {"leak", "safe", "broken", "abstain", "flaky"}
REGISTRY = ROOT / "oracle/controls/controls.json"


def inputs():
    rows = [json.loads(l) for l in open(RUN / "programs.jsonl")]
    with open(INPUTS / "pointer_round4.jsonl", "w") as f:
        for r in rows:
            if r["verdict"] in VOTING:
                f.write(json.dumps({"key": r["key"], "verdict": r["verdict"], "reasons": r["reasons"],
                                    "verifier_version": r["verifier_version"],
                                    "meta": {"flags": r["flags"], "transmit_kind": r["transmit_kind"], "K": r["K"]}}) + "\n")
    # samples: round 3's, plus the front end's own positive and negative controls
    samples = [json.loads(l) for l in open(INPUTS / "pht_samples_round3.jsonl")]
    reg = {c["id"]: c for c in json.load(open(REGISTRY))["controls"] if c["id"].startswith("own/PP-")}
    got = {json.loads(l)["id"].split("/", 1)[1]: json.loads(l) for l in open(RUN / "controls.jsonl")}
    for cid, c in sorted(reg.items()):
        if c["role"] not in ("positive", "negative"):
            continue          # the broken control is reported in the gate table, not as a sample
        name = cid.split("PP-", 1)[1]
        g = got.get(name)
        verdicts = {"harness": g["verdict"]} if g and g["verdict"] in VOTING else {}
        samples.append({"sample_id": cid, "set": "own", "class": c["class"], "mechanism": "PHT",
                        "role": c["role"], "expected": c["expected"], "verdicts": verdicts,
                        "reasons": {"harness": [g["reason"]]} if verdicts else {}})
    with open(INPUTS / "pht_samples_round4.jsonl", "w") as f:
        for s in samples:
            f.write(json.dumps(s) + "\n")
    print(f"pointer_round4.jsonl: {sum(r['verdict'] in VOTING for r in rows)} voting of {len(rows)}; "
          f"pht_samples_round4.jsonl: {len(samples)} samples")


def addendum():
    lift = [json.loads(l) for l in open(LIFT)]
    reason = collections.Counter()
    for r in lift:
        if r["status"] == "wrappable":
            reason[f"wrappable, {r['transmit_kind']} transmit"] += 1
        else:
            s = r["reason"]
            for k in ("no cache transmit", "architectural run", "alphabet too small", "does not assemble",
                      "Intel APX", "no in-bounds input"):
                if k in s:
                    s = k
                    break
            reason[f"abstain: {s}"] += 1
    L = ["", "## Planted-pointer front end (amendment 2026-12-13, second, item 8)", "",
         f"Run `{RUN.name}` (amendment 2026-12-17: the first run is void). Its program verdicts vote as `harness`; "
         "the store transmit kind failed its gate, so store-transmit programs have no harness vote.", "",
         f"### Lift coverage ({len(lift)} injected programs)", "", "| outcome | programs |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in sorted(reason.items(), key=lambda kv: -kv[1])]
    gate = (RUN / "report.md").read_text()
    start = gate.index("## Same-boot positive controls")
    end = gate.index("## Injected programs")
    L += ["", gate[start:end].replace("## ", "### ").rstrip()]
    with open(OUT / "report.md", "a") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    {"inputs": inputs, "addendum": addendum}[sys.argv[1]]()
