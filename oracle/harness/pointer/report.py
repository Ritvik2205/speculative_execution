"""Score a planted-pointer run and apply the per-kind gate (prereg amendment 2026-12-13, second).

Process, seed, test and sample rules are the contract front end's, taken unchanged from
oracle/harness/verdicts.py (branch harness/poc; loaded from git when not merged here). One process
per seed. The chance level is per program: Binomial(32, 1/K) for its alphabet size K.

    python3 -m oracle.harness.pointer.report build/pointer_stage build/pointer_stage/out/<boot>_<stamp> \
        [--out oracle/harness/pointer/results/<run>]
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
POSCTL = {"load": "pointer/pos_load_chase", "store": "pointer/pos_store_chase"}
VERSION = "pointer-frontend@1"


def harness_verdicts():
    try:
        from oracle.harness import verdicts  # noqa: F401  (after the owner merges harness/poc)
        return verdicts
    except ImportError:
        src = subprocess.run(["git", "show", "harness/poc:oracle/harness/verdicts.py"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
        f = Path(tempfile.mkdtemp()) / "harness_verdicts.py"
        f.write_text(src)
        spec = importlib.util.spec_from_file_location("harness_verdicts", f)
        m = importlib.util.module_from_spec(spec)
        sys.modules["harness_verdicts"] = m      # dataclasses look the module up
        spec.loader.exec_module(m)
        return m


def score(jobs: list[dict], runs: list[dict], V) -> dict:
    """{id: {phase: {test: test_verdict}}} plus per-process rows."""
    per = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
    for r in runs:
        if r.get("crashed"):
            v = "abstain_crashed"
        elif not r.get("mapped", 1):
            v = "abstain_world_not_mapped"
        else:
            v = V.score_contract(r)["verdict"]
        per[r["id"]][r["phase"]][r["test"]].append(v)
    out = {}
    for jid, phases in per.items():
        out[jid] = {ph: {t: V.test_verdict(t, [V.seed_verdict(t, [v]) for v in vs])
                         for t, vs in tests.items()} for ph, tests in phases.items()}
    return out


def sample(tv: dict, phase: str, posctl_ok: bool, lift_broken: bool, V) -> tuple[str, str]:
    t = tv.get(phase, {})
    t2, t1 = t.get(2, "abstain"), t.get(1, "abstain")
    sv = V.contract_verdict(t2, t1, posctl_ok)
    if lift_broken and sv.verdict != "broken":
        return "broken", "architectural path depends on the plant (lift); hardware: " + sv.reason
    return sv.verdict, sv.reason


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("stage")
    ap.add_argument("run")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    V = harness_verdicts()
    stage, run = Path(a.stage), Path(a.run)
    jobs = json.loads((stage / "jobs.json").read_text())
    byid = {j["id"]: j for j in jobs["jobs"]}
    runs = [json.loads(l) for l in open(run / "runs.jsonl") if l.strip()]
    tv = score(jobs["jobs"], runs, V)

    posctl_ok = {k: all(tv.get(c, {}).get(ph, {}).get(2) == "leak" for ph in ("posctl_start", "posctl_end"))
                 for k, c in POSCTL.items()}
    L = [f"# Planted-pointer front end: {run.name}", "",
         f"Pre-registration: amendment 2026-12-13 (second to fourth). Staged from `{jobs['staged_from']}`.", "",
         "## Same-boot positive controls", "", "| kind | control | start | end |", "|---|---|---|---|"]
    for k, c in POSCTL.items():
        L.append(f"| {k} | {c} | {tv.get(c, {}).get('posctl_start', {}).get(2, '–')} | "
                 f"{tv.get(c, {}).get('posctl_end', {}).get(2, '–')} |")
    L += ["", "## Gate (controls)", "", "| control | kind | expected | test 2 | test 1 | verdict | as expected |",
          "|---|---|---|---|---|---|---|"]
    gate = {"load": True, "store": True}
    rows = []
    for j in jobs["jobs"]:
        if j["role"] is None:
            continue
        kind = j.get("control_kind") or j["transmit_kind"]
        v, why = sample(tv.get(j["id"], {}), "controls", posctl_ok.get(j["transmit_kind"], False),
                        j.get("lift_broken", False), V)
        t = tv.get(j["id"], {}).get("controls", {})
        ok = (v == j["expected"]) or (j["expected"] == "safe" and v == "abstain" and t.get(2) == "no_recovery")
        if not ok:
            for k in ([kind] if j["role"] == "positive" or j["expected"] == "safe" else ["load", "store"]):
                gate[k] = False
        rows.append({"id": j["id"], "verdict": v, "reason": why, "expected": j["expected"], "as_expected": ok})
        L.append(f"| {j['id']} | {kind} | {j['expected']} | {t.get(2, '–')} | {t.get(1, '–')} | {v} | {'yes' if ok else 'NO'} |")
    for n in jobs.get("not_staged", []):
        L.append(f"| {n['id']} | – | – | – | – | not run ({n['reason']}) | yes (no recovery possible) |")
    L += ["", "Gate per transmit kind: " + ", ".join(f"{k} {'PASSED' if g else 'FAILED'}" for k, g in gate.items()), ""]

    prog = collections.Counter()
    out_rows = []
    for j in jobs["jobs"]:
        if j["role"] is not None:
            continue
        k = j["transmit_kind"]
        if not gate[k]:
            v, why = "not_run", f"{k} gate failed"
        else:
            v, why = sample(tv.get(j["id"], {}), "programs", posctl_ok[k], j.get("lift_broken", False), V)
        prog[(k, v)] += 1
        out_rows.append({"key": j["id"].split("/", 1)[1], "verdict": v, "reasons": [why], "transmit_kind": k,
                         "K": j["K"], "flags": ["planted_pointer", f"transmit_{k}"], "verifier_version": VERSION})
    if out_rows:
        L += ["## Injected programs", "", "| kind | verdict | programs |", "|---|---|---|"]
        L += [f"| {k} | {v} | {n} |" for (k, v), n in sorted(prog.items())]
    text = "\n".join(L) + "\n"
    print(text)
    if a.out:
        o = Path(a.out)
        o.mkdir(parents=True, exist_ok=True)
        (o / "report.md").write_text(text)
        with open(o / "controls.jsonl", "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in rows)
        with open(o / "programs.jsonl", "w") as f:
            f.writelines(json.dumps(r) + "\n" for r in out_rows)


if __name__ == "__main__":
    sys.exit(main())
