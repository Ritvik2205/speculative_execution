#!/usr/bin/env python3
"""Minimise V1 violations into cores on the i5 (prereg amendment 2026-12-20, items 2-3).

Runs with the sca-fuzzer venv python, from the stage dir (imports hw_label_variants from there).
Per population row (only --pilot rows unless --all):
  1. config = the violation's reproduce.yaml with the speculation/observation filters off (as the
     top-up replays did); inputs = the violation's recorded input_*.bin;
  2. minimise: rvzr_minimize_recorded.py (recorded inputs) with the stock instruction pass and
     fence pass only; timed;
  3. core: the minimised program, replayed 10 times on the recorded inputs (keep if 10/10);
  4. fenced twin: the core with lfence before every instruction of the measured region that the
     fence pass left unfenced (the points it marks as needed), replayed 10 times (keep if 0/10).
Resumable: rows with a result line are skipped. Writes only under --root.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hw_label_variants as hv  # noqa: E402

HOME = str(HERE.parent)        # the stage lives in the user's home; sudo/root has a different ~
REPS = 10
_INSTR = re.compile(r"^\s*[a-z]")


def resolve_src(src_dir: str) -> Path | None:
    rel = src_dir.replace(HOME + "/", "")
    for cand in (Path(src_dir), Path(HOME, "rvzr_v1topup/a/src", rel), Path(HOME, "rvzr_v1topup/b/src", rel)):
        if (cand / "reproduce.yaml").exists() and glob.glob(str(cand / "input_*.bin")):
            return cand
    return None


def make_twin(core: str) -> tuple[str, int]:
    """lfence before every instruction in the measured region not already preceded by one."""
    out, inside, prev_fence, added = [], False, False, 0
    for line in core.splitlines():
        s = line.strip()
        if s.startswith(".macro.measurement_start"):
            inside, prev_fence = True, False
            out.append(line)
            continue
        if s.startswith(".macro.measurement_end"):
            inside = False
        is_instr = bool(_INSTR.match(s)) and not s.endswith(":")
        if inside and is_instr:
            if s.lower().startswith("lfence"):
                prev_fence = True
                out.append(line)
                continue
            if not prev_fence:
                out.append("lfence")
                added += 1
            prev_fence = False
        out.append(line)
    return "\n".join(out) + "\n", added


def replay(a, cfg: Path, asm: Path, inputs: list[str]) -> list[str]:
    res = []
    for _ in range(REPS):
        rc, log = hv.run_one(a.rvzr, a.spec, cfg, asm, inputs, a.timeout)
        res.append(hv.classify_run(rc, log))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--all", action="store_true", help="every population row, not only the pilot")
    ap.add_argument("--python", default=f"{HOME}/sca-fuzzer/venv/bin/python3")
    ap.add_argument("--rvzr", default=f"{HOME}/sca-fuzzer/venv/bin/rvzr")
    ap.add_argument("--spec", default=f"{HOME}/sca-fuzzer/base_x86.json")
    ap.add_argument("--timeout", type=int, default=900, help="per replay, seconds")
    ap.add_argument("--min-timeout", type=int, default=6 * 3600, help="per minimisation, seconds")
    a = ap.parse_args(argv)
    root = Path(a.root)
    res_path = root / "results.jsonl"
    done = {json.loads(l)["group"] for l in open(res_path)} if res_path.exists() else set()
    env = {k: hv._read(p) for k, p in (("smt", "/sys/devices/system/cpu/smt/control"),
                                       ("spectre_v1", "/sys/devices/system/cpu/vulnerabilities/spectre_v1"),
                                       ("cmdline", "/proc/cmdline"))}
    env["started"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(root / "env.jsonl", "a") as f:
        f.write(json.dumps(env) + "\n")
    rows = [json.loads(l) for l in open(root / "population.jsonl")]
    rows = [r for r in rows if a.all or r["pilot"]]
    for r in rows:
        if r["group"] in done:
            continue
        wd = root / "work" / r["group"]
        wd.mkdir(parents=True, exist_ok=True)
        out = {"group": r["group"], "variant": r["variant"], "asm_sha256": r["asm_sha256"]}
        src = resolve_src(r["src_dir"])
        asm = Path(r["asm"])
        if src is None or not asm.exists():
            out.update(status="missing_source")
        elif hashlib.sha256(asm.read_bytes()).hexdigest() != r["asm_sha256"]:
            out.update(status="program_changed")
        else:
            cfg = wd / "config.yaml"
            hv.write_config(src, cfg, keep_filters=False)
            inputs = sorted(glob.glob(str(src / "input_*.bin")))
            core = wd / "core.asm"
            cmd = [a.python, str(HERE / "rvzr_minimize_recorded.py"), "--inputs", *inputs, "--",
                   "-s", a.spec, "-c", str(cfg), "-t", str(asm), "-i", str(len(inputs)),
                   "-o", str(core), "--input-outdir", str(wd / "core_inputs"),
                   "--enable-instruction-pass", "True", "--enable-fence-pass", "True"]
            t0 = time.time()
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=a.min_timeout, cwd=wd)
                log, rc = p.stdout + p.stderr, p.returncode
            except subprocess.TimeoutExpired as e:
                log, rc = f"timeout after {a.min_timeout}s\n{e.stdout or ''}", -9
            (wd / "minimise.log").write_text(log)
            out.update(minimise_seconds=round(time.time() - t0, 1), minimise_rc=rc, n_inputs=len(inputs))
            if "Could not reproduce" in log:
                out.update(status="no_reproduce_pass1")
            elif rc != 0 or not core.exists():
                out.update(status="minimise_failed")
            else:
                twin_text, added = make_twin(core.read_text())
                twin = wd / "twin.asm"
                twin.write_text(twin_text)
                t1 = time.time()
                c_runs = replay(a, cfg, core, inputs)
                t_runs = replay(a, cfg, twin, inputs)
                n_c, n_t = c_runs.count("violation"), t_runs.count("violation")
                status = ("core_flaky" if n_c < REPS else
                          "twin_not_clean" if n_t > 0 else "core")
                if "error" in c_runs + t_runs:
                    status = "replay_error"
                out.update(status=status, core_runs=c_runs, twin_runs=t_runs, twin_fences_added=added,
                           core_text=core.read_text(), twin_text=twin_text,
                           replay_seconds=round(time.time() - t1, 1))
        out["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(res_path, "a") as f:
            f.write(json.dumps(out) + "\n")
        print(f"{r['group']}: {out['status']} ({out.get('minimise_seconds')} s)", flush=True)
    print("=== minimiser run finished ===", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
