"""hw-rewrites@1 + hw-flags@1 on the V1 hardware programs in PHT round 6's scope:
rewrite, static check, window accounting and Unicorn equivalence per program.
No Spectector run.

Ticket "Exact flag rewrites for Spectector (PHT round 6)". Scope (ticket): the
programs Spectector judged in round 5 (`oracle/audit/inputs/hw_spectector_r5.jsonl`,
model leak or safe) plus those whose hw-rewrites@1 pass abstained on a later flag read
(`oracle/translate/results/hw_rewrites_programs.jsonl`, status rewrite_abstain with a
flag reason). Programs are built as round 5 built them (plan cell -> program.asm by
sha256 -> Intel to AT&T with identical machine code).

A program goes to Spectector in round 6 only if the composed pass changed it, did not
abstain, left no static loss, and is equivalent to the original in Unicorn on its
recorded Revizor inputs topped up to 1,000 generated ones.

    python3 -m oracle.translate.flags_programs [--jobs 8]

Writes oracle/translate/results/hw_flags_programs.jsonl (one row per program in scope).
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
OUT = ROOT / "oracle/translate/results/hw_flags_programs.jsonl"
R5 = ROOT / "oracle/audit/inputs/hw_spectector_r5.jsonl"
RW_PROGRAMS = ROOT / "oracle/translate/results/hw_rewrites_programs.jsonl"


def scope() -> dict[str, str]:
    """sha -> why it is in scope ('judged_r5' or 'flag_abstain_r5')."""
    out = {}
    for r in map(json.loads, open(R5)):
        if r["verdict"] in ("model_leak", "safe"):
            out[r["program_sha256"]] = "judged_r5"
    for r in map(json.loads, open(RW_PROGRAMS)):
        if r["status"] == "rewrite_abstain" and any("flags" in a or "flag state" in a for a in r["abstain"]):
            out.setdefault(r["sha"], "flag_abstain_r5")
    return out


def check_program(text: str, recorded: list, n_min: int = 1000, seed: int = 20261218) -> dict:
    from oracle.translate import rewrite_equiv as E
    from oracle.translate.flags import rewrite
    rw = rewrite(text, markers=True)
    inputs = list(recorded) + E.gen_inputs(max(0, n_min - len(recorded)), seed)
    r = E.equivalent(text, rw.text, inputs, seed=seed, original_marked=E._mark(text))
    r["n_recorded"] = len(recorded)
    r["pass"] = r["n_mismatch"] == 0
    return r


def one(item: tuple[str, str, str | None, str]) -> dict:
    sha, att, rec_dir, why = item
    from oracle.translate.gas import normalize
    from oracle.translate.flags import COMPOSED, rewrite
    from oracle.translate import rewrite_equiv as E
    rw = rewrite(att)
    row = {"sha": sha, "scope": why, "rewrite_version": COMPOSED, **rw.to_dict()}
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
    recorded = [E.load_revizor_input(p) for p in sorted(glob.glob(str(Path(rec_dir) / "input_*.bin")))] \
        if rec_dir else []
    eq = check_program(att, recorded)
    row["unicorn"] = eq
    row["status"] = "ready" if eq["pass"] else "unicorn_mismatch"
    return row


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args(argv)
    from oracle.audit.hw_spectector import find_programs, plan_cells, to_att
    from oracle.translate.rewrite_programs import recorded_dir
    sc = scope()
    by_sha = {}
    for c in plan_cells():
        by_sha.setdefault(c["asm_sha256"], c)
    progs = find_programs(set(sc))
    items, rows = [], []
    for sha in sorted(sc):
        if sha not in progs:
            rows.append({"sha": sha, "scope": sc[sha], "status": "not_found"})
            continue
        att, err = to_att(progs[sha])
        if att is None:
            rows.append({"sha": sha, "scope": sc[sha], "status": "unrunnable", "error": err})
            continue
        rd = recorded_dir(by_sha[sha])
        items.append((sha, att, str(rd) if rd else None, sc[sha]))
    with cf.ProcessPoolExecutor(a.jobs) as ex:
        for r in ex.map(one, items, chunksize=2):
            rows.append(r)
            print(r["sha"][:16], r["scope"], r["status"], r.get("unicorn", {}).get("first_mismatch", ""),
                  file=sys.stderr)
    rows.sort(key=lambda r: r["sha"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(dict(collections.Counter((r["scope"], r["status"]) for r in rows)))


if __name__ == "__main__":
    main()
