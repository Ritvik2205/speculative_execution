#!/usr/bin/env python3
"""Full lift records for gated-gen@2 wrappable rows (gated-gen@2 kept only a summary of the lift;
the template stage needs the alphabet). Re-runs gate_one on the gated body: same code, same
result, plus the full record. Writes rows the template stage reads (status, lift, gated_body).

    python3 gen/gated_relift.py oracle/build/gated_gen_v2/gated.jsonl out.jsonl
"""
import concurrent.futures as cf
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "gen", ROOT / "spec", ROOT / "v54"):
    sys.path.insert(0, str(p))


def relift(r):
    from gated_generation import ATT
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.harness.pointer import lift as PL
    from oracle.harness.pointer.lift_revizor import compile_template, drop_broken_training
    asm, _ = compile_template(render_spec_gate_tainted(r["gated_body"], attacker_reg=ATT))
    L = drop_broken_training(asm, PL.lift_text(asm))
    return {**r, "status": L["status"], "lift": L, "attacker_reg": ATT}


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    rows = [r for r in map(json.loads, open(src)) if r.get("status") == "wrappable"
            and r["cond"] not in ("reference",)]
    seen, uniq = set(), []
    for r in rows:                        # one body per canonical core
        if r["canonical"] not in seen:
            seen.add(r["canonical"])
            uniq.append(r)
    with cf.ProcessPoolExecutor(8) as ex:
        out = list(ex.map(relift, uniq))
    Path(dst).write_text("".join(json.dumps(r) + "\n" for r in out))
    print(f"{len(rows)} wrappable rows, {len(uniq)} distinct cores, "
          f"{sum(r['status'] == 'wrappable' for r in out)} still wrappable")
