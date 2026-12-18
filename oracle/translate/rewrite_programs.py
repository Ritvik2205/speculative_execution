"""hw-rewrites@1 on the 664 V1 hardware programs: rewrite, window accounting and
Unicorn equivalence per program. No Spectector run.

Prereg amendment 2026-12-18 (PHT round 5), items 1-3. For every program of the
V1 hardware top-up (built as `oracle/audit/hw_spectector.py` builds it: plan
cell -> program.asm by sha256 -> Intel to AT&T with identical machine code):

  * the rewrite pass (`oracle/translate/rewrite.py`): which rules applied, or
    why the program keeps abstaining;
  * static translation of the rewritten text (`gas.normalize`): any remaining
    loss (overflow/parity conditions, jrcxz, ...) keeps it abstaining;
  * window accounting: instructions and muAsm steps before and after, longest
    muAsm path from a conditional branch;
  * Unicorn equivalence of original and rewritten program on the program's
    recorded Revizor inputs (its violation directory) topped up to 1,000.

A program goes to Spectector in round 5 only if the pass changed it, did not
abstain, left no static loss, and passed the equivalence check.

    python3 -m oracle.translate.rewrite_programs [--jobs 8]

Writes oracle/translate/results/hw_rewrites_programs.jsonl (one row per program).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "oracle/translate/results/hw_rewrites_programs.jsonl"
ARCHIVE = Path.home() / "specexec-archive/i5"


def recorded_dir(cell: dict) -> Path | None:
    src = cell.get("src_dir") or ""
    if "/rvzr_runs/" not in src:
        return None
    p = ARCHIVE / ("rvzr_runs/" + src.split("/rvzr_runs/", 1)[1])
    return p if p.is_dir() else None


def one(item: tuple[str, str, str | None]) -> dict:
    sha, att, rec_dir = item
    from oracle.translate.gas import normalize
    from oracle.translate.rewrite import VERSION, rewrite
    from oracle.translate import rewrite_equiv as E
    rw = rewrite(att)
    row = {"sha": sha, "rewrite_version": VERSION, **rw.to_dict()}
    if not rw.changed:
        row["status"] = "unchanged"
        return row
    if rw.abstain:
        row["status"] = "rewrite_abstain"
        return row
    n = normalize(rw.text)
    row["static_losses"] = n.losses
    if n.losses or n.fidelity != "identical":
        row["status"] = "static_loss"
        return row
    recorded = [E.load_revizor_input(p) for p in sorted(glob.glob(str(Path(rec_dir) / "input_*.bin")))] if rec_dir else []
    eq = E.check_program(att, recorded)
    row["unicorn"] = eq
    row["status"] = "ready" if eq["pass"] else "unicorn_mismatch"
    return row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args(argv)
    from oracle.audit.hw_spectector import find_programs, plan_cells, to_att
    cells = plan_cells()
    by_sha = {}
    for c in cells:
        by_sha.setdefault(c["asm_sha256"], c)
    progs = find_programs(set(by_sha))
    items, rows = [], []
    for sha in sorted(by_sha):
        if sha not in progs:
            rows.append({"sha": sha, "status": "not_found"})
            continue
        att, err = to_att(progs[sha])
        if att is None:
            rows.append({"sha": sha, "status": "unrunnable", "error": err})
            continue
        rd = recorded_dir(by_sha[sha])
        items.append((sha, att, str(rd) if rd else None))
    with cf.ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, items, chunksize=2):
            rows.append(r)
            print(r["sha"][:16], r["status"], r.get("unicorn", {}).get("n_inputs", ""), file=sys.stderr)
    rows.sort(key=lambda r: r["sha"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(dict(collections.Counter(r["status"] for r in rows)))


if __name__ == "__main__":
    main()
