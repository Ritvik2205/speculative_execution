#!/usr/bin/env python3
"""flake_rerun.py: repeat existing Revizor hardware label runs to measure flake.

Ticket "Revizor flake re-run". The hardware labels come from `rvzr reproduce`
run 3 times per program variant (hw_label_variants.py): 3 of 3 = vulnerable,
0 of 3 = mitigated, a split was dropped. This script re-runs a stratified
sample of those (label set, group, variant) cells 10 times, with the same
command, config and recorded inputs, and reports how often the outcome splits.

A repetition differs from the next only by what the hardware does: `reproduce`
replays recorded inputs, so no seed changes the test. "Fresh seeds" has no
meaning for these runs.

  sample   (Mac)  draw the cells from the checksum-verified archive, write
                  plan.jsonl and the list of source directories to copy
  run      (i5, root)  run the plan; resumable; one environment record per pass
  report   (Mac)  tables from runs.jsonl

Two arms. `smt_on` repeats the conditions the labels were made under (every
label run had SMT on). `smt_off` repeats a subsample with SMT off, because a
sibling thread is a known source of false positives in Revizor.

Passes are the outer loop (every cell once, then every cell again), in a
shuffled order per pass, so drift over the days of the run spreads over all
cells and a stopped run is still balanced.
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
import hw_label_variants as hv  # noqa: E402  (same config rewrite and outcome rule as the labels)

SETS = ("rvzr_hwlabel", "rvzr_hwlabel_cf", "rvzr_hwlabel_nofence", "rvzr_hwlabel_train",
        "rvzr_mds_aug_replay")
I5_HOME = "/home/ritvik"
# cells per class, by what the 3-run label said
QUOTA = {"vulnerable": 25, "mitigated": 25, "split": 15, "not_run": 10, "cf_nonleak_extra": 8, "error": 4}
SMT_OFF_QUOTA = {"vulnerable": 8, "mitigated": 8, "split": 8}
REPS = {"smt_on": 10, "smt_off": 5}


def sha256(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def prior_outcome(outcomes: list[str]) -> str:
    if not outcomes:
        return "not_run"
    if "error" in outcomes:
        return "error"
    n = sum(o == "violation" for o in outcomes)
    if len(outcomes) >= 3 and n == len(outcomes):
        return "vulnerable"
    if len(outcomes) >= 3 and n == 0:
        return "mitigated"
    return "split"


def load_cells(archive: str) -> list[dict]:
    cells = []
    for s in SETS:
        root = os.path.join(archive, s)
        runs = collections.defaultdict(list)
        for line in open(os.path.join(root, "runs.jsonl")):
            if line.strip():
                r = json.loads(line)
                runs[(r["group"], r["variant"])].append(r["outcome"])
        for line in open(os.path.join(root, "plan.jsonl")):
            if not line.strip():
                continue
            p = json.loads(line)
            asm_local = p["asm"].replace(I5_HOME, archive)
            if not os.path.exists(asm_local):
                continue
            o = runs.get((p["group"], p["variant"]), [])
            cells.append({
                "set": s, "group": p["group"], "cls": p["cls"], "variant": p["variant"],
                "asm": p["asm"], "asm_sha256": sha256(asm_local), "src_dir": p["src_dir"],
                "src_in_archive": os.path.isdir(p["src_dir"].replace(I5_HOME, archive)),
                "prior_runs": o, "prior": prior_outcome(o),
            })
    return cells


def spread_pick(pool: list[dict], k: int, rng: random.Random) -> list[dict]:
    """k cells, taken round-robin over (set, variant) so no variant type or label set dominates."""
    by = collections.defaultdict(list)
    for c in pool:
        by[(c["set"], c["variant"])].append(c)
    keys = sorted(by)
    for key in keys:
        rng.shuffle(by[key])
    rng.shuffle(keys)
    out = []
    while len(out) < k and any(by[key] for key in keys):
        for key in keys:
            if by[key] and len(out) < k:
                out.append(by[key].pop())
    return out


def cmd_sample(a) -> int:
    rng = random.Random(a.seed)
    cells = load_cells(a.archive)
    cells.sort(key=lambda c: (c["set"], c["group"], c["variant"]))
    chosen, seen = [], set()

    def take(pool, k, stratum):
        pool = [c for c in pool if (c["set"], c["group"], c["variant"]) not in seen]
        for c in spread_pick(pool, k, rng):
            seen.add((c["set"], c["group"], c["variant"]))
            chosen.append({**c, "stratum": stratum})

    for cls in hv.CLASSES:
        mine = [c for c in cells if c["cls"] == cls]
        for prior in ("vulnerable", "mitigated", "split", "not_run", "error"):
            take([c for c in mine if c["prior"] == prior], QUOTA[prior], prior)
        take([c for c in mine if c["variant"] == "cf_nonleak" and c["prior"] in ("vulnerable", "mitigated")],
             QUOTA["cf_nonleak_extra"], "cf_nonleak_extra")

    off = set()
    for cls in hv.CLASSES:
        for prior, k in SMT_OFF_QUOTA.items():
            pool = [c for c in chosen if c["cls"] == cls and c["stratum"] == prior]
            for c in spread_pick(pool, k, rng):
                off.add((c["set"], c["group"], c["variant"]))

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    src_needed = set()
    with open(out / "plan.jsonl", "w") as f:
        for i, c in enumerate(chosen):
            c["cell"] = i
            c["arms"] = ["smt_on"] + (["smt_off"] if (c["set"], c["group"], c["variant"]) in off else [])
            if c["src_in_archive"]:
                src_needed.add(c["src_dir"])
            f.write(json.dumps(c) + "\n")
    # paths relative to the archive root, for rsync --files-from
    (out / "src_dirs.txt").write_text("".join(
        s.replace(I5_HOME + "/", "") + "/\n" for s in sorted(src_needed)))
    population = collections.Counter((c["cls"], c["prior"]) for c in cells)
    drawn = collections.Counter((c["cls"], c["stratum"]) for c in chosen)
    meta = {"seed": a.seed, "quota": QUOTA, "smt_off_quota": SMT_OFF_QUOTA, "reps": REPS,
            "population_cells": len(cells), "sampled_cells": len(chosen), "smt_off_cells": len(off),
            "population_by_class_prior": {f"{k[0]}/{k[1]}": v for k, v in sorted(population.items())},
            "sampled_by_class_stratum": {f"{k[0]}/{k[1]}": v for k, v in sorted(drawn.items())},
            "src_dirs_to_copy": len(src_needed)}
    (out / "sample_meta.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta, indent=1))
    return 0


# --------------------------------------------------------------------------- run (i5)
def _read(path: str) -> str:
    try:
        return open(path).read().strip()
    except OSError:
        return "unknown"


def environment() -> dict:
    def sh(cmd):
        try:
            return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20).stdout.strip()
        except Exception as e:  # noqa: BLE001
            return f"unknown ({e})"
    vul = "/sys/devices/system/cpu/vulnerabilities/"
    temps = [_read(p) for p in sorted(glob.glob("/sys/class/thermal/thermal_zone*/temp"))]
    return {
        "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "revizor_commit": sh(f"git -C {I5_HOME}/sca-fuzzer rev-parse HEAD"),
        "revizor_dirty": sh(f"git -C {I5_HOME}/sca-fuzzer status --porcelain --untracked-files=no | wc -l"),
        "kernel": sh("uname -r"), "boot": sh("uptime -s"), "cmdline": _read("/proc/cmdline"),
        "cpu": sh("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-"),
        "microcode": sh("grep -m1 microcode /proc/cpuinfo | cut -d: -f2-"),
        "smt": _read("/sys/devices/system/cpu/smt/control"),
        "online_cpus": _read("/sys/devices/system/cpu/online"),
        "ac_online": sh("cat /sys/class/power_supply/A*/online 2>/dev/null | head -1"),
        "governor": _read("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor"),
        "loadavg": _read("/proc/loadavg"), "thermal_millideg": temps,
        "executor": sh("grep '^rvzr_executor ' /proc/modules"),
        **{k: _read(vul + k) for k in ("spec_store_bypass", "mds", "l1tf", "spectre_v1", "spectre_v2")},
    }


def set_smt(want: str) -> str:
    ctl = "/sys/devices/system/cpu/smt/control"
    if _read(ctl) != want:
        with open(ctl, "w") as f:
            f.write(want)
        time.sleep(3)
    return _read(ctl)


STAT = {"violations": r"^Violations:\s*(\d+)", "effective_cls": r"Effective Cls:\s*([\d.]+)",
        "total_cls": r"Total Cls:\s*([\d.]+)", "inputs": r"Inputs per test case:\s*([\d.]+)",
        "duration": r"^Duration:\s*([\d.]+)"}


def parse_stats(log: str) -> dict:
    out = {}
    for k, pat in STAT.items():
        m = re.search(pat, log, re.M)
        out[k] = float(m.group(1)) if m else None
    out["smt_warning"] = "SMT is on" in log
    return out


def resolve_src(c: dict, root: Path) -> Path | None:
    for cand in (root / "src" / c["src_dir"].replace(I5_HOME + "/", ""), Path(c["src_dir"])):
        if cand.is_dir() and (cand / "reproduce.yaml").exists() and glob.glob(str(cand / "input_*.bin")):
            return cand
    return None


def cmd_run(a) -> int:
    root = Path(a.root)
    plan = [json.loads(line) for line in open(root / "plan.jsonl") if line.strip()]
    res_path = root / "runs.jsonl"
    done = set()
    if res_path.exists():
        for line in open(res_path):
            if line.strip():
                r = json.loads(line)
                done.add((r["arm"], r["rep"], r["cell"]))
    # preflight: every cell must have its program (unchanged) and its inputs
    ready, problems = [], []
    for c in plan:
        src = resolve_src(c, root)
        if not os.path.exists(c["asm"]):
            problems.append({"cell": c["cell"], "problem": "program missing"})
        elif sha256(c["asm"]) != c["asm_sha256"]:
            problems.append({"cell": c["cell"], "problem": "program differs from the archive copy"})
        elif src is None:
            problems.append({"cell": c["cell"], "problem": "inputs or reproduce.yaml missing"})
        else:
            ready.append({**c, "_src": src})
    (root / "preflight.json").write_text(json.dumps({"ready": len(ready), "problems": problems}, indent=1))
    print(f"preflight: {len(ready)} cells ready, {len(problems)} with problems", flush=True)
    if a.preflight_only:
        return 0 if not problems else 1
    smt_at_start = _read("/sys/devices/system/cpu/smt/control")
    arms = [x for x in a.arms if x in REPS]
    try:
        for arm in arms:
            got = set_smt("on" if arm == "smt_on" else "off")
            if got != ("on" if arm == "smt_on" else "off"):
                print(f"FATAL: could not set SMT for arm {arm} (control reads {got!r})", flush=True)
                return 1
            cells = [c for c in ready if arm in c["arms"]]
            reps = min(REPS[arm], a.max_reps) if a.max_reps else REPS[arm]
            for rep in range(reps):
                todo = [c for c in cells if (arm, rep, c["cell"]) not in done]
                if not todo:
                    continue
                with open(root / "env.jsonl", "a") as f:
                    f.write(json.dumps({"arm": arm, "rep": rep, **environment()}) + "\n")
                random.Random(f"{arm}-{rep}").shuffle(todo)
                for i, c in enumerate(todo):
                    wd = root / "work" / arm / f"{c['cell']:04d}"
                    wd.mkdir(parents=True, exist_ok=True)
                    cfg = wd / "config.yaml"
                    hv.write_config(c["_src"], cfg, keep_filters=False)
                    inputs = sorted(glob.glob(str(c["_src"] / "input_*.bin")))
                    t0 = time.time()
                    rc, log = hv.run_one(a.rvzr, a.spec, cfg, Path(c["asm"]), inputs, a.timeout)
                    secs = round(time.time() - t0, 1)
                    (wd / f"run_{rep}.log").write_text(log)
                    row = {"arm": arm, "rep": rep, "cell": c["cell"], "set": c["set"], "group": c["group"],
                           "cls": c["cls"], "variant": c["variant"], "rc": rc,
                           "outcome": hv.classify_run(rc, log), "seconds": secs,
                           "time": time.strftime("%Y-%m-%dT%H:%M:%S"), "n_inputs": len(inputs),
                           **parse_stats(log)}
                    with open(res_path, "a") as f:
                        f.write(json.dumps(row) + "\n")
                    print(f"[{arm} pass {rep + 1}/{reps} {i + 1}/{len(todo)}] {c['cls']} {c['variant']} "
                          f"{row['outcome']} {secs}s", flush=True)
    finally:
        print(f"restoring SMT to {smt_at_start!r}: now {set_smt(smt_at_start)!r}", flush=True)
    print("=== flake re-run finished ===", flush=True)
    return 0


# --------------------------------------------------------------------------- report (Mac)
def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    z, p = 1.96, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))


def verdict(outcomes: list[str]) -> str:
    """The label schema's verdict for one cell from its repetitions."""
    if any(o == "error" for o in outcomes):
        return "error"
    n = sum(o == "violation" for o in outcomes)
    return "vulnerable" if n == len(outcomes) else "mitigated" if n == 0 else "flaky"


def cmd_report(a) -> int:
    root = Path(a.root)
    plan = {c["cell"]: c for c in map(json.loads, open(root / "plan.jsonl"))}
    by = collections.defaultdict(dict)
    for line in open(root / "runs.jsonl"):
        r = json.loads(line)
        by[(r["arm"], r["cell"])][r["rep"]] = r
    L = []

    def rate(k, n):
        lo, hi = wilson(k, n)
        return f"{k}/{n} ({100 * k / n:.1f}%, 95% CI {100 * lo:.1f}–{100 * hi:.1f})" if n else "0/0"

    for arm in ("smt_on", "smt_off"):
        full = REPS[arm]
        cells = {cell: [rr[i]["outcome"] for i in sorted(rr)] for (ar, cell), rr in by.items()
                 if ar == arm and len(rr) >= full}
        partial = sum(1 for (ar, _), rr in by.items() if ar == arm and len(rr) < full)
        L += [f"## Arm {arm}: {len(cells)} cells with all {full} repetitions ({partial} incomplete, left out)", ""]
        if not cells:
            continue
        L += ["| class | label from 3 runs | cells | same at all repetitions | flaky | opposite | error |", "|---|---|---|---|---|---|---|"]
        for cls in hv.CLASSES:
            for prior in ("vulnerable", "mitigated", "split", "not_run", "error"):
                ids = [c for c in cells if plan[c]["cls"] == cls and plan[c]["prior"] == prior]
                if not ids:
                    continue
                v = collections.Counter(verdict(cells[c]) for c in ids)
                same = v[prior] if prior in ("vulnerable", "mitigated") else 0
                opp = v["mitigated" if prior == "vulnerable" else "vulnerable"] if prior in ("vulnerable", "mitigated") else 0
                extra = "" if prior in ("vulnerable", "mitigated") else f" (vulnerable {v['vulnerable']}, mitigated {v['mitigated']})"
                L.append(f"| {cls} | {prior} | {len(ids)} | {rate(same, len(ids)) if prior in ('vulnerable', 'mitigated') else '–'}{extra} | "
                         f"{rate(v['flaky'], len(ids))} | {opp} | {v['error']} |")
        L += ["", "| class | variant | cells | vulnerable | mitigated | flaky | error |", "|---|---|---|---|---|---|---|"]
        tab = collections.defaultdict(collections.Counter)
        for c, o in cells.items():
            tab[(plan[c]["cls"], plan[c]["variant"])][verdict(o)] += 1
        for (cls, var), v in sorted(tab.items()):
            n = sum(v.values())
            L.append(f"| {cls} | {var} | {n} | {v['vulnerable']} | {v['mitigated']} | {v['flaky']} | {v['error']} |")
        # how many repetitions are needed to see the flake
        flaky = [o for o in cells.values() if verdict(o) == "flaky"]
        L += ["", f"Flaky cells at {full} repetitions: {len(flaky)}. Seen as a split within the first k repetitions:", ""]
        L.append(", ".join(f"k={k}: {sum(verdict(o[:k]) == 'flaky' for o in flaky)}" for k in range(2, full + 1)))
        hist = collections.Counter(sum(x == "violation" for x in o) for o in cells.values())
        L += ["", "Violations per cell (count of cells): " + ", ".join(f"{k}/{full}: {hist[k]}" for k in range(full + 1)), ""]
        nl = [c for c in cells if plan[c]["variant"] == "cf_nonleak"]
        if nl:
            v = collections.Counter(verdict(cells[c]) for c in nl)
            L += [f"cf_nonleak: {len(nl)} cells; vulnerable {v['vulnerable']}, mitigated {v['mitigated']}, flaky {v['flaky']}.", ""]
    both = [c for c in plan if len(by.get(("smt_on", c), {})) >= REPS["smt_off"] and len(by.get(("smt_off", c), {})) >= REPS["smt_off"]]
    if both:
        k = REPS["smt_off"]
        t = collections.Counter()
        for c in both:
            on = verdict([by[("smt_on", c)][i]["outcome"] for i in range(k)])
            off = verdict([by[("smt_off", c)][i]["outcome"] for i in range(k)])
            t[(plan[c]["cls"], on, off)] += 1
        L += [f"## SMT on against SMT off, same cells, first {k} repetitions of each", "",
              "| class | SMT on | SMT off | cells |", "|---|---|---|---|"]
        L += [f"| {cls} | {on} | {off} | {n} |" for (cls, on, off), n in sorted(t.items())]
    text = "\n".join(L) + "\n"
    (root / "report.md").write_text(text)
    print(text)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sample")
    s.add_argument("--archive", default=os.path.expanduser("~/specexec-archive/i5"))
    s.add_argument("--out", required=True)
    s.add_argument("--seed", type=int, default=20261130)
    r = sub.add_parser("run")
    r.add_argument("--root", required=True)
    r.add_argument("--rvzr", default=f"{I5_HOME}/sca-fuzzer/venv/bin/rvzr")
    r.add_argument("--spec", default=f"{I5_HOME}/sca-fuzzer/base_x86.json")
    r.add_argument("--timeout", type=int, default=600)
    r.add_argument("--arms", nargs="+", default=["smt_on", "smt_off"])
    r.add_argument("--max-reps", type=int, default=0)
    r.add_argument("--preflight-only", action="store_true")
    p = sub.add_parser("report")
    p.add_argument("--root", required=True)
    a = ap.parse_args(argv)
    return {"sample": cmd_sample, "run": cmd_run, "report": cmd_report}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
