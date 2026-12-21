"""Stage bodies in the PHT gadget template pht_v1 for the i5 (Mac side).

Prereg amendment 2026-12-20 (second), the sure-gadget set. A template leak needs, on the same
boot: the body recovered at 10/10 replays with the architectural test clean, its fenced twin
clean, and the null-body controls clean. For every wrappable body in a lift file (revizor-lift or
gated-gen output: records with `body`, `attacker_reg`/`gated_body`, `lift`) this stages four jobs
that share the body's lift parameters (alphabet, training inputs, attack input):

  pht_v1/<id>/body          render_spec_gate_tainted(body, attacker_reg)
  pht_v1/<id>/twin          the same with fenced=True (lfence after the template's gate)
  pht_v1/<id>/null_empty    the frozen null-body control oracle/templates/pht/null_empty.s
  pht_v1/<id>/null_nop      the frozen null-body control oracle/templates/pht/null_nop.s

on top of the front end's gate controls (stage.py --lift controls_lift.jsonl). Every file named in
oracle/templates/pht/template.json is checked against its frozen sha256 first.

    python3 -m oracle.harness.pointer.stage_template --lift oracle/harness/pointer/results/lift_revizor_v1_88_masks.jsonl \
        --out build/template_stage
    ssh -t i5 'sudo SEEDS=10 bash ~/template_stage/run_pointer.sh'
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

from oracle.harness.pointer import stage as ST

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEMPLATE = ROOT / "oracle/templates/pht/template.json"


def check_template() -> dict:
    t = json.loads(TEMPLATE.read_text())
    bad = []
    for f, h in t["files_sha256"].items():
        if f.startswith("harness/poc:"):
            data = subprocess.run(["git", "show", f.replace("harness/poc:", "harness/poc:", 1)], cwd=ROOT,
                                  capture_output=True, check=True).stdout
        else:
            data = (ROOT / f).read_bytes()
        if hashlib.sha256(data).hexdigest() != h:
            bad.append(f)
    if bad:
        raise SystemExit(f"template pht_v1 files changed since freezing: {bad}")
    return t


def main(argv=None):
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.harness.pointer.lift_revizor import compile_template
    ap = argparse.ArgumentParser()
    ap.add_argument("--lift", nargs="+", required=True, help="revizor-lift / gated-gen jsonl files")
    ap.add_argument("--controls", default=str(HERE / "results/controls_lift.jsonl"))
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    t = check_template()
    out = Path(a.out)
    ST.main(["--lift", a.controls, "--out", str(out)])         # core, front end, launcher, gate controls
    meta = json.loads((out / "jobs.json").read_text())
    src = out / "src"
    src.mkdir()
    nulls = {k: ROOT / f"oracle/templates/pht/{k}.s" for k in ("null_empty", "null_nop")}
    n = 0
    for lf in a.lift:
        for r in map(json.loads, open(lf)):
            if r.get("status") != "wrappable":
                continue
            ident = r.get("group") or f"{r['cond'].replace(':', '_')}_{r['wid']}"
            body = r.get("gated_body") or r["body"]
            reg = r.get("attacker_reg", "r15")
            # broken training inputs were dropped by the lift (revizor-lift@2 / gated-gen), so the
            # pointer-lift flag no longer applies; the hardware's test 1 is the architectural check.
            L = {**r["lift"], "lift_broken": False}
            base = re.sub(r"[^A-Za-z0-9_.-]", "_", ident)
            for variant, fenced in (("body", False), ("twin", True)):
                asm, err = compile_template(render_spec_gate_tainted(body, attacker_reg=reg, fenced=fenced))
                if asm is None:
                    raise SystemExit(f"{ident}/{variant}: does not compile: {err}")
                p = src / f"{base}.{variant}.s"
                p.write_text(asm)
                meta["jobs"].append(ST.stage_one(out, f"pht_v1/{ident}/{variant}", p, L, {
                    "role": None, "template": t["template"], "variant": variant, "source": Path(lf).name,
                    "attacker_reg": reg, "expected": "safe" if fenced else None}))
            for k, p in nulls.items():
                meta["jobs"].append(ST.stage_one(out, f"pht_v1/{ident}/{k}", p, L, {
                    "role": None, "template": t["template"], "variant": k, "source": Path(lf).name,
                    "expected": "safe"}))
            n += 1
    meta["template"] = {"name": t["template"], "manifest_sha256":
                        hashlib.sha256(TEMPLATE.read_bytes()).hexdigest()}
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    print(f"template stage: {n} bodies x 4 jobs; total jobs {len(meta['jobs'])}; "
          f"page 0 needed by {sum(j['needs_page0'] for j in meta['jobs'])}")


if __name__ == "__main__":
    main()
