"""Stage the harness run of conformance V4-4 (V4-2 with mfence) for the i5. Runs on the Mac; touches no hardware.

Ticket "Haunted on store-bypass samples" (.scratch/label-verification-replan/issues/40-haunted-store-bypass.md),
owner decision 2026-12-18: queue a harness run of the V4-2 mfence twin on the i5 AFTER the class top-up
(running there until about 22 Dec). Do not start it earlier.

Why: Haunted cannot decode lfence, so the measured store-bypass negative V4-2 is unrunnable for it. V4-4 is the
same program with mfence; its expected verdict (safe, reasoned) is in oracle/conformance/manifest.json, written
before any run. A harness verdict on it gives Haunted a measured store-bypass negative it can run (its 32-bit
port is oracle/haunted/ports/V4-2-mfence.s). V4-4 is a conformance sample, not a control: adding it to
oracle/controls/controls.json would change the registry hash frozen by the pre-registration (amendment
2026-12-08, second; current hash in oracle/audit/run.py), so it is not there.

It reuses the harness's own staging code (branch harness/poc, worktree ../SpecExec-harness): the
`conformance_jobs` function of oracle/harness/stage.py, pointed at this checkout's conformance suite, which
holds V4-4. Staged jobs:
  conformance/V4-1   store-bypass positive control (the same-boot control a safe verdict needs)
  conformance/V4-2   the lfence twin, measured safe: same-boot reference
  conformance/V4-4   the sample

    python3 -m oracle.haunted.stage_v4_mfence_i5            # writes build/v4_mfence_stage/ (gitignored)

Then, after the class top-up has finished and on a DEFAULT boot (store-bypass verdicts count only where the
SSBD prctl exists; a mitigations=off boot abstains), SMT off, owner:

    rsync -a --delete build/v4_mfence_stage/ i5:~/v4_mfence_stage/
    ssh -t i5 'sudo PHASES=contract SEEDS=10 ONLY="^conformance/V4-[124]$" bash ~/v4_mfence_stage/harness/run_validation.sh'
    rsync -a i5:~/v4_mfence_stage/out/ build/v4_mfence_stage/out/
    python3 ~/SpecExec-harness/oracle/harness/report.py build/v4_mfence_stage build/v4_mfence_stage/out/<boot>_<stamp>

PHASES=contract (any value other than all/controls/adapter) runs: build, the V4-1 positive control at start
and end, then the three contract jobs; no confident-wrong runs and no adapter phase, so the prefetch MSR is
never touched. SEEDS=10 follows amendment 2026-12-08 (third). Store-bypass jobs run V4_PROCS=3 processes
per seed (the harness default). Estimated time: a few minutes.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS_WT = Path(os.environ.get("HARNESS_WORKTREE", ROOT.parent / "SpecExec-harness"))
HARNESS_BRANCH = "harness/poc"
HARNESS_AT_LEAST = "d24f2790a"      # gate-run harness (c31386cd4) plus the fixes used for the 12-06 runs
OUT = ROOT / "build" / "v4_mfence_stage"
KEEP = ("conformance/V4-1", "conformance/V4-2", "conformance/V4-4")


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


def main() -> int:
    if not (HARNESS_WT / "oracle/harness/stage.py").exists():
        sys.exit(f"harness worktree not found at {HARNESS_WT} (set HARNESS_WORKTREE)")
    if git(HARNESS_WT, "rev-parse", "--abbrev-ref", "HEAD") != HARNESS_BRANCH:
        sys.exit(f"{HARNESS_WT} is not on {HARNESS_BRANCH}")
    subprocess.run(["git", "-C", str(HARNESS_WT), "merge-base", "--is-ancestor", HARNESS_AT_LEAST, "HEAD"], check=True)
    if git(HARNESS_WT, "status", "--porcelain", "--", "oracle/harness"):
        sys.exit("harness worktree has uncommitted changes under oracle/harness: stage from a committed harness")
    spec = importlib.util.spec_from_file_location("harness_stage", HARNESS_WT / "oracle/harness/stage.py")
    stage = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stage)
    stage.CONF = ROOT / "oracle/conformance"            # this checkout's suite holds V4-4
    controls = json.loads((ROOT / "oracle/controls/controls.json").read_text())["controls"]
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "contract").mkdir(parents=True)
    jobs = [j for j in stage.conformance_jobs(OUT, controls) if j["id"] in KEEP]
    if sorted(j["id"] for j in jobs) != sorted(KEEP) or any(j["frontend"] != "contract" or j["driver"] != "v4" for j in jobs):
        sys.exit(f"unexpected jobs: {jobs}")
    import hashlib
    for j in jobs:
        j["sha256"] = hashlib.sha256((OUT / j["file"]).read_bytes()).hexdigest()
    keep_files = {Path(j["file"]).name for j in jobs} | {"ext_stubs.s"}
    for f in (OUT / "contract").iterdir():
        if f.name not in keep_files:
            f.unlink()
    shutil.copytree(HARNESS_WT / "oracle/harness", OUT / "harness",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "pointer"))
    staged_from = f"{git(ROOT, 'rev-parse', '--short=12', 'HEAD')} (suite) + {HARNESS_BRANCH}@{git(HARNESS_WT, 'rev-parse', '--short=12', 'HEAD')} (harness)"
    (OUT / "jobs.json").write_text(json.dumps({"staged_from": staged_from, "jobs": jobs,
                                               "purpose": "V4-4 (V4-2 with mfence) for Haunted's store-bypass negative; run after the class top-up"},
                                              indent=1))
    for j in jobs:
        print(f"{j['id']:20} role={j['role']:10} expected={j['expected']} ({j['expected_basis']})  {j['file']}")
    print(f"staged {len(jobs)} jobs in {OUT} from {staged_from}; see this file's docstring for the i5 commands")
    return 0


if __name__ == "__main__":
    sys.exit(main())
