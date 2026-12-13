"""PHT round 2: Spectector upstream on the V1 hardware programs.

Prereg amendment 2026-12-11. The 664 programs of the V1 hardware top-up
(oracle/revizor/results/v1_topup/{a,b,c}/plan.jsonl, by asm_sha256) are found
locally by content hash, turned from Revizor Intel text into AT&T (identical
machine code required), and handed to the translation layer, which abstains on
any program it cannot pass without loss. Entry pc 0, no policy (rule J3: Revizor
programs declare none). Two runs at 300 s, a split is flaky, a killed run gets
one more pair at 3600 s.

Output: oracle/audit/inputs/hw_spectector.jsonl, one row per pair side and per
control program, {key, verdict, reasons, verifier_version, program_sha256, ...}
in the shape oracle.audit.sources.spectector_results reads. Only coverage is
printed.

    python3 -m oracle.audit.hw_spectector --jobs 6
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import glob
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOPUP = ROOT / "oracle/revizor/results/v1_topup"
SEARCH = [ROOT / "oracle/revizor", Path.home() / "specexec-archive"]
OUT = ROOT / "oracle/audit/inputs/hw_spectector.jsonl"
OUT_R3 = ROOT / "oracle/audit/inputs/hw_spectector_r3.jsonl"   # amendment 2026-12-13
PAIR_FILES = ["eval/pairs/data/pairs_hw.jsonl", "eval/pairs/data/pool2/pairs_hw_pool2.jsonl"]


def plan_cells() -> list[dict]:
    cells = []
    for ph in "abc":
        for line in open(TOPUP / ph / "plan.jsonl"):
            c = json.loads(line)
            c["phase"] = ph
            cells.append(c)
    return cells


def find_programs(shas: set[str]) -> dict[str, Path]:
    found = {}
    for root in SEARCH:
        for p in glob.glob(str(root / "**" / "program.asm"), recursive=True):
            h = hashlib.sha256(Path(p).read_bytes()).hexdigest()
            if h in shas and h not in found:
                found[h] = Path(p)
    return found


def to_att(path: Path) -> tuple[str | None, str]:
    from oracle.revizor_asm import load_program
    from oracle.translate import asm as A
    src = "\n".join(load_program(path))
    att, err = A.intel_to_att(src)
    if att is None:
        return None, f"Intel text does not assemble: {err}"
    if not A.same_program(A.assemble(src, "intel"), A.assemble(att)):
        return None, "Intel to AT&T changed the machine code"
    return att, ""


def _timed_out(r: dict) -> bool:
    return r["verdict"] == "unrunnable" and any("137" in x or "time limit" in x for x in r["reasons"])


def run_once(items: list[tuple[str, str]], tag: str, timeout: int, n_jobs: int,
             pro: str | None = None) -> dict[str, dict]:
    from oracle.translate.spectector_run import Sample, run_batch
    size = max(1, -(-len(items) // max(1, n_jobs)))
    chunks = [items[k:k + size] for k in range(0, len(items), size)]

    def one(i_chunk):
        i, chunk = i_chunk
        ss = [Sample(sha[:16], att, None, "SPECTRE_V1", prologue=pro) for sha, att in chunk]
        return [r.to_dict() for r in run_batch(ss, None, timeout=timeout, batch=f"hw_v1_{tag}_{i}")]
    out = {}
    with cf.ThreadPoolExecutor(n_jobs) as ex:
        for res in ex.map(one, enumerate(chunks)):
            for r in res:
                out[r["sample_id"]] = r
    return out


def combine(r1: dict, r2: dict, timeout: int) -> dict:
    v = r1["verdict"] if r1["verdict"] == r2["verdict"] else "flaky"
    return {"verdict": "model_leak" if v == "leak" else v, "runs": [r1["verdict"], r2["verdict"]],
            "reasons": r1["reasons"][:1], "fidelity": r1.get("translation", {}).get("fidelity"),
            "timeout": timeout, "verifier_version": r1["verifier_version"]}


def pair_keys(cells: list[dict]) -> list[tuple[str, str]]:
    """(pair side key, program sha256) for every V1 hardware pair side with a top-up cell."""
    from oracle.audit.sources import load_pairs
    by_cell = {(c["group"].split("_")[-1], c["variant"]): c["asm_sha256"] for c in cells}
    out = []
    for p in load_pairs(PAIR_FILES):
        if p["label_source"] != "hardware":
            continue
        g = p["base"].split("::")[1]
        for side, v in zip(("leak", "safe"), p["kind"].split("|")):
            if (g, v) in by_cell:
                out.append((p[f"{side}_key"], by_cell[(g, v)]))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--round", type=int, choices=(2, 3), default=2,
                    help="3: Revizor inputs made secret by the input prologue (amendment 2026-12-13)")
    a = ap.parse_args(argv)
    pro, out_path, pfx = None, OUT, ""
    if a.round == 3:
        from oracle.translate.revizor_inputs import VERSION, gate, prologue
        if not gate():
            sys.exit("input prologue gate failed; round 3 does not run (amendment 2026-12-13, item 3)")
        pro, out_path, pfx = prologue(), OUT_R3, "r3_"
    cells = plan_cells()
    shas = {c["asm_sha256"] for c in cells}
    progs = find_programs(shas)
    missing = shas - set(progs)
    print(f"{len(shas)} programs, {len(progs)} found locally", file=sys.stderr)

    per_sha: dict[str, dict] = {}
    items = []
    for sha in sorted(progs):
        att, err = to_att(progs[sha])
        if att is None:
            per_sha[sha] = {"verdict": "unrunnable", "reasons": [err], "verifier_version": ""}
        else:
            items.append((sha, att))
    for sha in missing:
        per_sha[sha] = {"verdict": "unrunnable", "reasons": ["program not found locally"], "verifier_version": ""}

    r1 = run_once(items, pfx + "r1", 300, a.jobs, pro)
    r2 = run_once(items, pfx + "r2", 300, a.jobs, pro)
    slow = [(s, t) for s, t in items if _timed_out(r1[s[:16]]) or _timed_out(r2[s[:16]])]
    if slow:
        print(f"{len(slow)} killed at 300 s; rerunning at 3600 s", file=sys.stderr)
        r1.update(run_once(slow, pfx + "r1long", 3600, a.jobs, pro))
        r2.update(run_once(slow, pfx + "r2long", 3600, a.jobs, pro))
    slow_ids = {s for s, _ in slow}
    for sha, _ in items:
        per_sha[sha] = combine(r1[sha[:16]], r2[sha[:16]], 3600 if sha in slow_ids else 300)

    if pro:
        for v in per_sha.values():
            v["prologue"] = VERSION
    with out_path.open("w") as f:
        for key, sha in pair_keys(cells):
            f.write(json.dumps({"key": key, "program_sha256": sha, **per_sha[sha]}) + "\n")
        for c in cells:
            if c["phase"] == "c":
                f.write(json.dumps({"key": f"control:{c['group']}:{c['variant']}",
                                    "program_sha256": c["asm_sha256"], **per_sha[c["asm_sha256"]]}) + "\n")
    cov = collections.Counter("judged" if v["verdict"] in ("model_leak", "safe") else v["verdict"]
                              for v in per_sha.values())
    print("programs:", dict(cov), file=sys.stderr)


if __name__ == "__main__":
    main()
