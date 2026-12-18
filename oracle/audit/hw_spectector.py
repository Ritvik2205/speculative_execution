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

Round 5 (amendment 2026-12-18): programs made readable by hw-rewrites@1
(oracle/translate/rewrite.py; per-program check in
oracle/translate/results/hw_rewrites_programs.jsonl) run again, one container
per program, with round 3's prologue, command and judge; every other program
keeps its round 3 row. Output oracle/audit/inputs/hw_spectector_r5.jsonl.

    python3 -m oracle.audit.hw_spectector --round 5 --jobs 6

Round 6 (amendment 2026-12-18, second): programs in the round's scope that
hw-rewrites@1 + hw-flags@1 make exact (oracle/translate/flags.py; per-program check
in oracle/translate/results/hw_flags_programs.jsonl) run again the same way; in-scope
programs the pass cannot repair abstain ("flag fault not repaired"), with their round 5
verdict kept in the row; every other program keeps its round 5 row. Output
oracle/audit/inputs/hw_spectector_r6.jsonl.

    python3 -m oracle.audit.hw_spectector --round 6 --jobs 6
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
OUT_R5 = ROOT / "oracle/audit/inputs/hw_spectector_r5.jsonl"   # amendment 2026-12-18
OUT_R6 = ROOT / "oracle/audit/inputs/hw_spectector_r6.jsonl"   # amendment 2026-12-18 (second)
FL_GATE_U = ROOT / "oracle/translate/results/hw_flags_gate_unicorn.jsonl"
FL_GATE_S = ROOT / "oracle/translate/results/hw_flags_gate_spectector.jsonl"
FL_PROGRAMS = ROOT / "oracle/translate/results/hw_flags_programs.jsonl"
RW_GATE = ROOT / "oracle/translate/results/hw_rewrites_gate.jsonl"
RW_PROGRAMS = ROOT / "oracle/translate/results/hw_rewrites_programs.jsonl"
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
             pro: str | None = None, per_program: bool = False) -> dict[str, dict]:
    """Spectector on every (sha, AT&T text). One container per chunk of programs, or with
    `per_program` one container per program (round 5)."""
    from oracle.translate.spectector_run import Sample, run_batch
    size = 1 if per_program else max(1, -(-len(items) // max(1, n_jobs)))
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


def rewrite_gate_passed() -> bool:
    """hw-rewrites@1 gate (amendment 2026-12-18, item 3): every Unicorn unit check passed and
    every Spectector probe on rewritten text gave its committed expected verdict."""
    from oracle.translate.rewrite import VERSION
    if not RW_GATE.exists():
        return False
    rows = [json.loads(l) for l in open(RW_GATE)]
    uni = [r for r in rows if r["check"] == "unicorn"]
    spec = [r for r in rows if r["check"] == "spectector" and r["mode"] == "rewritten"]
    return (bool(uni) and bool(spec) and all(r["pass"] for r in uni) and all(r["match"] for r in spec)
            and all(r["rewrite_version"] == VERSION for r in spec))


def round5(jobs: int) -> None:
    """PHT round 5 (amendment 2026-12-18): Spectector on the programs hw-rewrites@1 made
    readable, with round 3's prologue, command and judge; every other program keeps its
    round 3 row."""
    from oracle.translate.revizor_inputs import VERSION as PRO, prologue
    from oracle.translate.rewrite import VERSION as RW, rewrite
    if not rewrite_gate_passed():
        sys.exit("hw-rewrites@1 gate not passed; round 5 does not run (amendment 2026-12-18, item 3)")
    prog = {r["sha"]: r for r in map(json.loads, open(RW_PROGRAMS))}
    r3 = {}
    for l in open(OUT_R3):
        r = json.loads(l)
        r3.setdefault(r["program_sha256"], {k: v for k, v in r.items() if k not in ("key", "program_sha256")})
    cells = plan_cells()
    shas = {c["asm_sha256"] for c in cells}
    progs = find_programs(shas)
    items, per_sha = [], {}
    for sha in sorted(shas):
        p = prog.get(sha, {"status": "missing"})
        base = dict(r3[sha])
        if p["status"] == "ready":
            att, err = to_att(progs[sha])
            rw = rewrite(att)
            assert rw.ok and rw.rules == p["rules"], sha
            items.append((sha, rw.text))
            per_sha[sha] = {"rewrite": {"version": RW, "rules": rw.rules, "window": rw.window,
                                        "n_ins_before": rw.n_ins_before, "n_ins_after": rw.n_ins_after}}
            continue
        base["round5"] = {"status": p["status"], "rewrite_version": RW,
                          **({"why": p["abstain"]} if p.get("abstain") else {}),
                          **({"static_losses": p["static_losses"]} if p.get("static_losses") else {}),
                          **({"unicorn": p["unicorn"]} if p.get("unicorn") else {})}
        if p["status"] in ("rewrite_abstain", "unicorn_mismatch"):
            assert base["verdict"] not in ("model_leak", "safe"), sha
            why = p.get("abstain") or [f"Unicorn equivalence failed: {p['unicorn']['first_mismatch']}"]
            base["reasons"] = ["hw-rewrites@1 abstained: " + w for w in why] + base["reasons"]
        per_sha[sha] = base
    print(f"round 5: {len(items)} rewritten programs to run", file=sys.stderr)
    r1 = run_once(items, "r5_r1", 300, jobs, prologue(), per_program=True)
    r2 = run_once(items, "r5_r2", 300, jobs, prologue(), per_program=True)
    slow = [(s, t) for s, t in items if _timed_out(r1[s[:16]]) or _timed_out(r2[s[:16]])]
    if slow:
        print(f"{len(slow)} killed at 300 s; rerunning at 3600 s", file=sys.stderr)
        r1.update(run_once(slow, "r5_r1long", 3600, jobs, prologue(), per_program=True))
        r2.update(run_once(slow, "r5_r2long", 3600, jobs, prologue(), per_program=True))
    slow_ids = {s for s, _ in slow}
    for sha, _ in items:
        rw = per_sha[sha]["rewrite"]
        per_sha[sha] = {**combine(r1[sha[:16]], r2[sha[:16]], 3600 if sha in slow_ids else 300),
                        "prologue": PRO, "rewrite": rw, "round": 5}
    with OUT_R5.open("w") as f:
        for key, sha in pair_keys(cells):
            f.write(json.dumps({"key": key, "program_sha256": sha, **per_sha[sha]}) + "\n")
        for c in cells:
            if c["phase"] == "c":
                f.write(json.dumps({"key": f"control:{c['group']}:{c['variant']}",
                                    "program_sha256": c["asm_sha256"], **per_sha[c["asm_sha256"]]}) + "\n")
    run5 = [per_sha[s] for s, _ in items]
    print("round 5 runs:", dict(collections.Counter(v["verdict"] for v in run5)), file=sys.stderr)


def flags_gate_passed() -> bool:
    """hw-flags@1 gate (amendment 2026-12-18 (second), item 3): every Unicorn form equivalent,
    the mutation caught in every family, every rewritten probe and every regression probe as
    committed."""
    from oracle.translate.flags import COMPOSED
    if not (FL_GATE_U.exists() and FL_GATE_S.exists()):
        return False
    u = [json.loads(l) for l in open(FL_GATE_U)]
    sp = [json.loads(l) for l in open(FL_GATE_S)]
    uni = [r for r in u if r["check"].startswith("unicorn")]
    fams = {}
    for r in u:
        if r["check"] == "mutation":
            fams.setdefault(r["form"].split()[0][:-1], []).append(not r["pass"])
    rw = [r for r in sp if r["mode"] == "rewritten"]
    return (bool(uni) and all(r["pass"] for r in uni) and bool(fams) and all(any(v) for v in fams.values())
            and bool(rw) and all(r["match"] for r in rw)
            and all(r["rewrite_version"] == COMPOSED for r in rw))


def round6(jobs: int) -> None:
    """PHT round 6 (amendment 2026-12-18, second)."""
    from oracle.translate.revizor_inputs import VERSION as PRO, prologue
    from oracle.translate.flags import COMPOSED, rewrite
    if not flags_gate_passed():
        sys.exit("hw-flags@1 gate not passed; round 6 does not run (amendment 2026-12-18 (second), item 3)")
    prog = {r["sha"]: r for r in map(json.loads, open(FL_PROGRAMS))}
    r5 = {}
    for l in open(OUT_R5):
        r = json.loads(l)
        r5.setdefault(r["program_sha256"], {k: v for k, v in r.items() if k not in ("key", "program_sha256")})
    cells = plan_cells()
    shas = {c["asm_sha256"] for c in cells}
    progs = find_programs(set(prog))
    items, per_sha = [], {}
    for sha in sorted(shas):
        base = dict(r5[sha])
        p = prog.get(sha)
        if p is None:
            per_sha[sha] = base                                  # out of scope: round 5 row
            continue
        if p["status"] == "ready":
            att, err = to_att(progs[sha])
            rw = rewrite(att)
            assert not rw.abstain and rw.changed and rw.rules == p["rules"], sha
            items.append((sha, rw.text))
            per_sha[sha] = {"rewrite": {"version": COMPOSED, "rules": rw.rules, "window": rw.window,
                                        "n_ins_before": rw.n_ins_before, "n_ins_after": rw.n_ins_after,
                                        "fix_conditions": rw.fix_conds, "n_fix_readers": rw.n_fix,
                                        "n_materialised_writers": rw.n_mat},
                            "round5_verdict": base["verdict"], "scope": p["scope"]}
            continue
        why = p.get("abstain") or p.get("static_losses") or \
            [f"Unicorn equivalence failed: {p.get('unicorn', {}).get('first_mismatch')}"]
        per_sha[sha] = {"verdict": "abstain", "round5_verdict": base["verdict"], "scope": p["scope"],
                        "reasons": ["flag fault not repaired: hw-flags@1 " + p["status"] + ": " + str(w)
                                    for w in why] + base.get("reasons", [])[:2],
                        "verifier_version": base.get("verifier_version", ""), "prologue": PRO, "round": 6,
                        "round6": {"status": p["status"], "rewrite_version": COMPOSED}}
    print(f"round 6: {len(items)} rewritten programs to run", file=sys.stderr)
    r1 = run_once(items, "r6_r1", 300, jobs, prologue(), per_program=True)
    r2 = run_once(items, "r6_r2", 300, jobs, prologue(), per_program=True)
    slow = [(s, t) for s, t in items if _timed_out(r1[s[:16]]) or _timed_out(r2[s[:16]])]
    if slow:
        print(f"{len(slow)} killed at 300 s; rerunning at 3600 s", file=sys.stderr)
        r1.update(run_once(slow, "r6_r1long", 3600, jobs, prologue(), per_program=True))
        r2.update(run_once(slow, "r6_r2long", 3600, jobs, prologue(), per_program=True))
    slow_ids = {s for s, _ in slow}
    for sha, _ in items:
        extra = per_sha[sha]
        per_sha[sha] = {**combine(r1[sha[:16]], r2[sha[:16]], 3600 if sha in slow_ids else 300),
                        "prologue": PRO, "round": 6, **extra}
    with OUT_R6.open("w") as f:
        for key, sha in pair_keys(cells):
            f.write(json.dumps({"key": key, "program_sha256": sha, **per_sha[sha]}) + "\n")
        for c in cells:
            if c["phase"] == "c":
                f.write(json.dumps({"key": f"control:{c['group']}:{c['variant']}",
                                    "program_sha256": c["asm_sha256"], **per_sha[c["asm_sha256"]]}) + "\n")
    print("round 6 runs:", dict(collections.Counter(per_sha[s]["verdict"] for s, _ in items)), file=sys.stderr)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--round", type=int, choices=(2, 3, 5, 6), default=2,
                    help="3: Revizor inputs made secret by the input prologue (amendment 2026-12-13); "
                         "5: plus hw-rewrites@1 (amendment 2026-12-18)")
    a = ap.parse_args(argv)
    if a.round == 5:
        return round5(a.jobs)
    if a.round == 6:
        return round6(a.jobs)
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
