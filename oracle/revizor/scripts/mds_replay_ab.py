#!/usr/bin/env python3
"""MDS one-boot replay experiment (ticket "MDS one-boot replay experiment",
design in docs/research/2026-11-18-mds-replay-failure.md §4, branch
research/mds-replay-failure).

Two parts, both in one boot of the i5, both resumable:

  filters   `rvzr reproduce -i <recorded inputs>` on the 3 August MDS programs
            (the "0/6"), 5 of the October MDS programs (the 99/99 reference)
            and 2 L1TF controls, with the speculation and observation filters
            ON and OFF alternating (ABAB, starting arm flips each rep).
            Decides between "filters-in-reproduce artefact", "session
            artefact" and "box changed".

  nullinj   the 8 MDS programs re-tested with fresh boosted inputs
            (`-n 100`, no `-i`) under `nullinj-assist` and, with the same
            fresh data seed, under the original `seq-assist` as a paired
            control. Survives nullinj -> stale (non-zero) data forwarded, MDS
            family. Violates only under seq-assist -> consistent with zero
            injection (LVI-Null).

Run (owner, root, executor module loaded):
    sudo python3 mds_replay_ab.py run --root ~/rvzr_mds_ab
Report (Mac, after copying the root dir back):
    python3 oracle/revizor/scripts/mds_replay_ab.py report --root <dir>

Writes only under --root: plan.json, env.jsonl (one record per block),
runs.jsonl (one line per run), configs/, logs/.
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flake_rerun import environment, parse_stats as _flake_stats, set_smt  # noqa: E402

I5_HOME = "/home/ritvik"
RVZR = f"{I5_HOME}/sca-fuzzer/venv/bin/rvzr"
SPEC = f"{I5_HOME}/sca-fuzzer/base_x86.json"
EXECUTOR_KO = f"{I5_HOME}/sca-fuzzer/rvzr/executor_km/rvzr_executor.ko"

AUG = [f"{I5_HOME}/rvzr_runs/baseline/MDS/violation-260811-{t}" for t in ("074739", "074926", "075123")]
L1TF = [f"{I5_HOME}/rvzr_runs/baseline/L1TF/violation-260811-{t}" for t in ("075907", "080043")]
OCT_GLOB = f"{I5_HOME}/rvzr_flake/src/rvzr_runs/mc_260918_104145/mds/*/violation-*"
N_OCT = 5
PLAN_SEED = 20261206
FILTER_REPS = 10
NULLINJ_REPS = 3
NULLINJ_INPUTS = 100
TIMEOUT = 900

EXTRA_STATS = {"fast_path": r"Fast Path:\s*(\d+)", "spec_filter": r"Speculation Filter:\s*(\d+)",
               "obs_filter": r"Observation Filter:\s*(\d+)"}
VIOLATION_MARKER = "Violations detected"


def parse_stats(log: str) -> dict:
    out = _flake_stats(log)
    for k, pat in EXTRA_STATS.items():
        m = re.search(pat, log)
        out[k] = int(m.group(1)) if m else None
    return out


def classify(rc: int, log: str) -> str:
    if "Traceback" in log or "[ERROR]" in log:
        return "error"
    if VIOLATION_MARKER in log:
        return "violation"
    return "none" if rc == 0 else "error"


def sha256(p: str) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


# --------------------------------------------------------------------------- plan
def make_plan() -> dict:
    """Oct programs: one per generator seed, seeded draw, so the 5 are
    different programs rather than near-duplicates from one campaign seed."""
    by_seed = collections.defaultdict(list)
    for d in sorted(glob.glob(OCT_GLOB)):
        by_seed[Path(d).parent.name].append(d)
    rng = random.Random(PLAN_SEED)
    seeds = sorted(by_seed)
    rng.shuffle(seeds)
    oct_dirs = [rng.choice(by_seed[s]) for s in seeds[:N_OCT]]
    progs = ([{"dir": d, "group": "aug_mds", "cls": "MDS"} for d in AUG]
             + [{"dir": d, "group": "oct_mds", "cls": "MDS"} for d in oct_dirs]
             + [{"dir": d, "group": "l1tf_control", "cls": "L1TF"} for d in L1TF])
    for p in progs:
        p["id"] = Path(p["dir"]).name
        p["asm_sha256"] = sha256(f"{p['dir']}/program.asm")
        p["n_inputs"] = len(glob.glob(f"{p['dir']}/input_*.bin"))
    # fresh data seeds for nullinj, one per (program, rep), shared by the pair
    used = set()
    for p in progs:
        for line in open(f"{p['dir']}/reproduce.yaml"):
            m = re.match(r"data_generator_seed:\s*(\d+)", line)
            if m:
                used.add(int(m.group(1)))
    nullinj_seeds = {}
    for p in progs:
        if p["cls"] != "MDS":
            continue
        for r in range(NULLINJ_REPS):
            s = rng.randrange(1, 2**31 - 1)
            while s in used:
                s = rng.randrange(1, 2**31 - 1)
            used.add(s)
            nullinj_seeds[f"{p['id']}/{r}"] = s
    return {"plan_seed": PLAN_SEED, "filter_reps": FILTER_REPS, "nullinj_reps": NULLINJ_REPS,
            "nullinj_inputs": NULLINJ_INPUTS, "programs": progs, "nullinj_seeds": nullinj_seeds}


# --------------------------------------------------------------------------- configs
def filter_config(src: str, on: bool) -> str:
    text = open(f"{src}/reproduce.yaml").read()
    val = "true" if on else "false"
    for key in ("enable_speculation_filter", "enable_observation_filter"):
        text, n = re.subn(rf"^{key}:.*$", f"{key}: {val}", text, flags=re.M)
        if n == 0:
            text += f"\n{key}: {val}\n"
    return text


def contract_config(src: str, clause: str, seed: int) -> str:
    """org-config.yaml (the fuzzing config, no reproduce overrides) with the
    execution clause replaced, filters off, 2 inputs per class, fresh seed."""
    out, skip = [], False
    for line in open(f"{src}/org-config.yaml").read().splitlines():
        if skip:
            if re.match(r"^\s+-", line):
                continue
            skip = False
        if re.match(r"^contract_execution_clause:", line):
            skip = True
            continue
        if re.match(r"^(enable_speculation_filter|enable_observation_filter|inputs_per_class|"
                    r"data_generator_seed):", line):
            continue
        out.append(line)
    out += ["", "# mds_replay_ab: contract refinement",
            "contract_execution_clause:", f"  - {clause}",
            "enable_speculation_filter: false", "enable_observation_filter: false",
            "inputs_per_class: 2", f"data_generator_seed: {seed}", ""]
    return "\n".join(out)


def jobs(plan: dict) -> list[dict]:
    """Every run in execution order. Filters first (the decisive test), then
    the contract refinement. Within a rep the program order is shuffled and
    the filter arm that goes first flips, so neither drift nor order can
    stand in for the arm."""
    rng = random.Random(plan["plan_seed"] + 1)
    out = []
    for rep in range(plan["filter_reps"]):
        progs = plan["programs"][:]
        rng.shuffle(progs)
        arms = ("on", "off") if rep % 2 == 0 else ("off", "on")
        for p in progs:
            for f in arms:
                out.append({"part": "filters", "prog": p["id"], "arm": f"filters_{f}", "rep": rep})
    mds = [p for p in plan["programs"] if p["cls"] == "MDS"]
    for rep in range(plan["nullinj_reps"]):
        progs = mds[:]
        rng.shuffle(progs)
        arms = ("nullinj-assist", "seq-assist") if rep % 2 == 0 else ("seq-assist", "nullinj-assist")
        for p in progs:
            for c in arms:
                out.append({"part": "nullinj", "prog": p["id"], "arm": c, "rep": rep})
    return out


# --------------------------------------------------------------------------- run (i5)
def cmd_run(a) -> int:
    root = Path(os.path.expanduser(a.root))
    (root / "configs").mkdir(parents=True, exist_ok=True)
    (root / "logs").mkdir(exist_ok=True)
    plan_path = root / "plan.json"
    if not plan_path.exists():
        plan_path.write_text(json.dumps(make_plan(), indent=1))
    plan = json.loads(plan_path.read_text())
    progs = {p["id"]: p for p in plan["programs"]}
    problems = [p["id"] for p in plan["programs"]
                if not os.path.exists(f"{p['dir']}/program.asm") or sha256(f"{p['dir']}/program.asm") != p["asm_sha256"]
                or len(glob.glob(f"{p['dir']}/input_*.bin")) != p["n_inputs"]]
    print(f"preflight: {len(progs)} programs, problems: {problems or 'none'}", flush=True)
    if problems or a.preflight_only:
        return 1 if problems else 0
    if "rvzr_executor" not in open("/proc/modules").read():
        print("FATAL: rvzr_executor not loaded", flush=True)
        return 1
    if a.smt and set_smt(a.smt) != a.smt:
        print(f"FATAL: could not set SMT {a.smt}", flush=True)
        return 1

    res_path = root / "runs.jsonl"
    done = set()
    if res_path.exists():
        done = {(r["part"], r["prog"], r["arm"], r["rep"])
                for r in map(json.loads, filter(str.strip, open(res_path)))}
    todo = [j for j in jobs(plan) if (j["part"], j["prog"], j["arm"], j["rep"]) not in done]
    print(f"{len(todo)} runs to do ({len(done)} done)", flush=True)
    block = None
    for i, j in enumerate(todo):
        if (j["part"], j["rep"]) != block:          # one environment record per block
            block = (j["part"], j["rep"])
            env = environment()
            env["executor_ko_md5"] = subprocess.run(["md5sum", EXECUTOR_KO], capture_output=True,
                                                    text=True).stdout.split(" ")[0]
            env["executor_sysfs"] = {Path(f).name: open(f).read().strip()
                                     for f in sorted(glob.glob("/sys/rvzr_executor/print_*"))
                                     if os.access(f, os.R_OK)}
            with open(root / "env.jsonl", "a") as fh:
                fh.write(json.dumps({"part": j["part"], "rep": j["rep"], **env}) + "\n")
        p = progs[j["prog"]]
        tag = f"{j['part']}_{j['prog']}_{j['arm']}_r{j['rep']}"
        cfg = root / "configs" / f"{tag}.yaml"
        if j["part"] == "filters":
            cfg.write_text(filter_config(p["dir"], j["arm"] == "filters_on"))
            cmd = [RVZR, "reproduce", "-s", SPEC, "-c", str(cfg), "-t", f"{p['dir']}/program.asm",
                   "-i", *sorted(glob.glob(f"{p['dir']}/input_*.bin"))]
            seed = None
        else:
            seed = plan["nullinj_seeds"][f"{p['id']}/{j['rep']}"]
            cfg.write_text(contract_config(p["dir"], j["arm"], seed))
            cmd = [RVZR, "reproduce", "-s", SPEC, "-c", str(cfg), "-t", f"{p['dir']}/program.asm",
                   "-n", str(plan["nullinj_inputs"])]
        t0 = time.time()
        try:
            pr = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT)
            rc, log = pr.returncode, pr.stdout + pr.stderr
        except subprocess.TimeoutExpired as e:
            rc, log = -9, f"[ERROR] timeout after {TIMEOUT}s\n{e.stdout or ''}"
        (root / "logs" / f"{tag}.log").write_text(log)
        rec = {**j, "group": p["group"], "cls": p["cls"], "data_seed": seed, "rc": rc,
               "outcome": classify(rc, log), "wall": round(time.time() - t0, 1),
               "smt": open("/sys/devices/system/cpu/smt/control").read().strip(),
               "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **parse_stats(log)}
        with open(res_path, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(f"[{i + 1}/{len(todo)}] {tag} {rec['outcome']} {rec['wall']}s", flush=True)
    print("=== mds replay finished ===", flush=True)
    return 0


# --------------------------------------------------------------------------- report (Mac)
def cmd_report(a) -> int:
    root = Path(a.root)
    runs = [json.loads(line) for line in open(root / "runs.jsonl") if line.strip()]
    plan = json.loads((root / "plan.json").read_text())
    groups = {p["id"]: p["group"] for p in plan["programs"]}
    cell = collections.defaultdict(lambda: collections.Counter())
    for r in runs:
        cell[(r["part"], r["prog"], r["arm"])][r["outcome"]] += 1
    lines = ["# MDS one-boot replay: results", ""]
    lines.append("## Filters on vs off (recorded inputs)\n")
    lines.append("| group | program | filters on | filters off |")
    lines.append("|---|---|---|---|")
    for p in plan["programs"]:
        on, off = cell[("filters", p["id"], "filters_on")], cell[("filters", p["id"], "filters_off")]
        lines.append(f"| {p['group']} | {p['id']} | {on['violation']}/{sum(on.values())} | "
                     f"{off['violation']}/{sum(off.values())} |")
    agg = collections.defaultdict(lambda: collections.Counter())
    for (part, prog, arm), c in cell.items():
        agg[(part, groups[prog], arm)].update(c)
    lines += ["", "| group | arm | violation | none | error |", "|---|---|---|---|---|"]
    for k in sorted(agg):
        c = agg[k]
        lines.append(f"| {k[0]}:{k[1]} | {k[2]} | {c['violation']} | {c['none']} | {c['error']} |")
    lines += ["", "## nullinj-assist vs seq-assist (fresh inputs, paired seeds)\n",
              "| group | program | nullinj-assist | seq-assist | eff. classes (nullinj / seq) |",
              "|---|---|---|---|---|"]
    eff = collections.defaultdict(list)
    for r in runs:
        if r["part"] == "nullinj":
            eff[(r["prog"], r["arm"])].append(r.get("effective_cls"))
    for p in plan["programs"]:
        if p["cls"] != "MDS":
            continue
        n, s = cell[("nullinj", p["id"], "nullinj-assist")], cell[("nullinj", p["id"], "seq-assist")]
        lines.append(f"| {p['group']} | {p['id']} | {n['violation']}/{sum(n.values())} | "
                     f"{s['violation']}/{sum(s.values())} | {eff[(p['id'], 'nullinj-assist')]} / "
                     f"{eff[(p['id'], 'seq-assist')]} |")
    envs = [json.loads(line) for line in open(root / "env.jsonl") if line.strip()]
    keys = ("revizor_commit", "kernel", "boot", "cmdline", "microcode", "smt", "ac_online", "governor",
            "executor_ko_md5", "mds", "l1tf")
    lines += ["", "## Environment", "", f"{len(envs)} block records."]
    for k in keys:
        vals = sorted({str(e.get(k)) for e in envs})
        lines.append(f"- {k}: {' | '.join(vals)}")
    text = "\n".join(lines) + "\n"
    (root / "report.md").write_text(text)
    print(text)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--root", default=f"{I5_HOME}/rvzr_mds_ab")
    r.add_argument("--smt", choices=("on", "off"), default="on",
                   help="SMT state for the whole run (labels were made with SMT on)")
    r.add_argument("--preflight-only", action="store_true")
    r.set_defaults(fn=cmd_run)
    p = sub.add_parser("report")
    p.add_argument("--root", required=True)
    p.set_defaults(fn=cmd_report)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
