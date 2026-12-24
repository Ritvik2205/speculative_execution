#!/usr/bin/env python3
"""Stage counterfactual families (gen/counterfactual.py) in pht_v1 for the i5 (Mac side).

Per family: the parent leak, its gate-fenced twin, the two frozen null bodies and every variant, all
with the PARENT's attack input, training inputs and planted values. The template files are checked
against their frozen hashes, and every program is rebuilt through the template's own compiler path
and must give the bytes the generator checked.

    python3 -m oracle.harness.pointer.stage_counterfactual --families oracle/build/counterfactual_v1/pilot.jsonl \
        --out oracle/build/counterfactual_v1/stage
    (--gate-fences adds the three fences of amendment 2026-12-24 to every family)
    ssh -t i5 'sudo SEEDS=10 bash ~/cf_stage/run_pointer.sh'
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import json
import re
from pathlib import Path

from gen import counterfactual as CF
from oracle.harness.pointer import stage as ST
from oracle.harness.pointer.replay_rounds import replay
from oracle.harness.pointer.stage_template import HERE, ROOT, TEMPLATE, check_template


def programs(f: dict, gate_fences: bool = False) -> list[dict]:
    """[{variant, body, fenced, predicted, needs_page0, sha}] for one family, null bodies excluded."""
    p0 = f["lift"]["needs_page0"]
    out = [{"variant": "body", "body": f["parent"], "fenced": False, "predicted": "leak", "needs_page0": p0},
           {"variant": "twin", "body": f["parent"], "fenced": True, "predicted": "safe", "needs_page0": p0}]
    for k, v in f["variants"].items():
        out.append({"variant": k, "body": v["body"], "fenced": False, "predicted": v["predicted"],
                    "needs_page0": v["needs_page0"], "sha": v["code_sha256"]})
    for k, pred in CF.GATE_FENCES.items() if gate_fences else ():
        out.append({"variant": k, "body": f["parent"], "fenced": False, "predicted": pred, "needs_page0": p0, "gate": k})
    return out


def _stage(args):
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.archleak import tainted as T
    from oracle.harness.pointer.lift_revizor import compile_template
    out, f, p, template = args
    ident = re.sub(r"[^A-Za-z0-9_.-]", "_", f["id"])
    asm, err = compile_template(render_spec_gate_tainted(p["body"], attacker_reg=f["attacker_reg"], fenced=p["fenced"]))
    if asm is None:
        raise SystemExit(f"{ident}/{p['variant']}: does not compile: {err}")
    if "gate" in p:
        asm = CF.gate_fence(asm, p["gate"])
    if "sha" in p:
        code, err = T.assemble(asm)
        if code is None or hashlib.sha256(code).hexdigest() != p["sha"]:
            raise SystemExit(f"{ident}/{p['variant']}: staged bytes differ from the checked ones {err}")
    src = out / "src" / f"{ident}.{p['variant']}.s"
    src.write_text(asm)
    # broken training inputs were dropped by the parent's lift, as in stage_template
    lift = {**f["lift"], "lift_broken": False, "needs_page0": p["needs_page0"]}
    return ST.stage_one(out, f"pht_v1/{ident}/{p['variant']}", src, lift, {
        "role": None, "template": template, "family": f["id"], "variant": p["variant"], "predicted": p["predicted"]})


def check_fenced(args) -> str:
    """'' if a gate-fenced program passes the generator's leak-side emulator checks, else why not."""
    ident, code, L = args
    why = CF.check(code, L, True)[0]
    for mis in (True, False):
        why = why or replay(code, L["mode"], L["x"], L["train_xs"], [a["value"] for a in L["alphabet"]],
                            rounds=10, mistrain=mis).get("why", "")
    return f"{ident}: {why}" if why else ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--families", required=True)
    ap.add_argument("--controls", default=str(HERE / "results/controls_lift.jsonl"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--gate-fences", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    t = check_template()
    out = Path(a.out)
    if out.exists() and any(out.iterdir()) and not (out / "jobs.json").exists():
        raise SystemExit(f"{out} exists and is not a stage directory")       # ST.main deletes it
    ST.main(["--lift", a.controls, "--out", str(out)])
    meta = json.loads((out / "jobs.json").read_text())
    (out / "src").mkdir()
    fams = [json.loads(l) for l in open(a.families)]
    with cf.ThreadPoolExecutor(a.workers) as ex:
        meta["jobs"] += list(ex.map(_stage, [(out, f, p, t["template"]) for f in fams for p in programs(f, a.gate_fences)]))
    if a.gate_fences:                  # emulation in its own processes: a fork after it is slow
        from oracle.archleak import tainted as T
        by = {f["id"]: f["lift"] for f in fams}
        todo = [(j["id"], out / "src" / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', j['family'])}.{j['variant']}.s", by[j["family"]])
                for j in meta["jobs"] if j.get("variant") in CF.GATE_FENCES]
        with cf.ThreadPoolExecutor(a.workers) as ex:
            codes = list(ex.map(lambda t: T.assemble(t[1].read_text())[0], todo))
        with cf.ProcessPoolExecutor(a.workers) as ex:
            bad = [w for w in ex.map(check_fenced, [(i, c, L) for (i, _, L), c in zip(todo, codes)], chunksize=4) if w]
        if bad:
            raise SystemExit("gate fences failing the emulator checks:\n" + "\n".join(bad))
        print(f"{len(todo)} gate-fenced programs pass the emulator checks")
    for f in fams:
        ident = re.sub(r"[^A-Za-z0-9_.-]", "_", f["id"])
        for k in ("null_empty", "null_nop"):
            meta["jobs"].append(ST.stage_one(out, f"pht_v1/{ident}/{k}", ROOT / f"oracle/templates/pht/{k}.s",
                                             {**f["lift"], "lift_broken": False},
                                             {"role": None, "template": t["template"], "family": f["id"],
                                              "variant": k, "predicted": "safe"}))
    meta["template"] = {"name": t["template"], "manifest_sha256": hashlib.sha256(TEMPLATE.read_bytes()).hexdigest()}
    meta["families_sha256"] = hashlib.sha256(Path(a.families).read_bytes()).hexdigest()
    (out / "jobs.json").write_text(json.dumps(meta, indent=1))
    print(f"counterfactual stage: {len(fams)} families, {len(meta['jobs'])} jobs with controls")


if __name__ == "__main__":
    main()
