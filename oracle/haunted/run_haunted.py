"""Run Binsec/Haunted (pinned image, oracle/verifier_versions.json -> haunted) on the 32-bit ports.

Ticket "Haunted on store-bypass samples" (.scratch/label-verification-replan/issues/40-haunted-store-bypass.md).

    python3 -m oracle.haunted.run_haunted            # build ports, run every config, write results
    python3 -m oracle.haunted.run_haunted V4-1 F-1   # a subset

Per port (oracle/haunted/ports/<id>.s, linked with ports/layout.c by gcc -m32 inside the image):
  nospec   -relse-spectre-pht none     -relse-spectre-stl none        speculation off (broken check)
  stl      -relse-spectre-pht none     -relse-spectre-stl haunted-ite store bypass only
  pht      -relse-spectre-pht haunted  -relse-spectre-stl none        conditional branches only
  pht+stl  -relse-spectre-pht haunted  -relse-spectre-stl haunted-ite both
The scored speculation-on run is `stl` for store-bypass samples and `pht` for V1 and broken ones;
`pht+stl` is recorded as context. Writes results/runs.jsonl (one row per run) and
results/haunted.jsonl (one row per sample, the matrix's input). Ids, verdicts and our own
configs only: no third-party content.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from pathlib import Path

from oracle.haunted.verdicts import run_verdict, sample_verdict

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "oracle" / "haunted"
PORTS = HERE / "ports"
RES = HERE / "results"
VERSIONS = json.loads((ROOT / "oracle" / "verifier_versions.json").read_text())["verifiers"]
IMAGE = VERSIONS["haunted"]["runner"]["local_tag"]   # QEMU wrapper around the pinned image

# port id -> (matrix id, class, store-bypass sample?)
PORTS_META = {
    "V4-1": ("conformance/V4-1", "SPECTRE_V4", True),
    "V4-2": ("conformance/V4-2", "SPECTRE_V4", True),
    "V4-3": ("conformance/V4-3", "SPECTRE_V4", True),
    # 32-bit port of conformance V4-4 (V4-2 with mfence), added to the suite after this port first ran
    "V4-2-mfence": ("conformance/V4-4", "SPECTRE_V4", True),
    "F-1": ("conformance/F-1", "SPECTRE_V1", False),
    "F-2": ("conformance/F-2", "SPECTRE_V1", False),
    "F-4": ("conformance/F-4", "SPECTRE_V1", False),
    "W-1": ("conformance/W-1", "SPECTRE_V1", False),
    "BR-1": ("conformance/BR-1", "BROKEN", False),
}
CONFIGS = {
    "nospec": ("none", "none"),
    "stl": ("none", "haunted-ite"),
    "pht": ("haunted", "none"),
    "pht+stl": ("haunted", "haunted-ite"),
}
WINDOW, STORE_BUFFER = 200, 20     # Haunted's defaults (relse_options.ml)
TIMEOUT_S, SOLVER_TIMEOUT_S = 600, 60
# As the haunted_bench scripts (python_scripts/params.py), but with finite path/depth limits so a
# limit is reported as Unknown instead of running unbounded.
SETTINGS = ("-relse -relse-fp 1 -sse-depth 1000 -relse-paths 1000 -fml-solver boolector "
            f"-fml-solver-timeout {SOLVER_TIMEOUT_S} -relse-timeout {TIMEOUT_S} "
            f"-relse-speculative-window {WINDOW} -relse-store-buffer {STORE_BUFFER}")
COMMON = SETTINGS + " -entrypoint victim -relse-high-sym secret"   # run_m32.py sets its own entrypoint

# In the container: build, write the memory file from the symbol table, run.
SCRIPT = r"""
set -e
export PATH=/home/binsec/src:/home/boolector-3.2.0/build/bin:$PATH
cd /work
mkdir -p build
gcc -m32 -march=i386 -ffreestanding -static -nostdlib -no-pie -fno-pic -fno-common -O0 -Wl,-e,victim \
    -o build/{pid} ports/layout.c ports/{pid}.s
addr() {{ nm build/{pid} | awk -v s="$1" '$3==s {{print "0x"$1}}'; }}
{{
  echo 'esp<32>:=0xffffcc18;'
  echo 'ebp<32>:=0x00000000;'
  echo "@[$(addr array1_size),4] from_file;"
  echo "@[$(addr ptr_slow),4] from_file;"
  {edi}
}} > build/{pid}.mem
cat build/{pid}.mem
objdump -d --no-show-raw-insn build/{pid} | sed -n '/<victim>:/,$p'
echo '=== haunted'
set +e
cd build
qemu-x86_64-static /home/binsec/src/binsec {pid} {common} -sse-memory {pid}.mem -relse-spectre-pht {pht} -relse-spectre-stl {stl}
echo "=== exit $?"
"""


def run_one(pid: str, cfg: str) -> dict:
    _, cls, is_v4 = PORTS_META[pid]
    pht, stl = CONFIGS[cfg]
    # Store bypass: the harness calls victim(0) (contract.c round_v4), so x is concrete 0.
    # V1 and broken samples: x is the attacker's, low and unconstrained.
    edi = "echo 'edi<32>:=0x00000000;'" if is_v4 else ":"
    script = SCRIPT.format(pid=pid, edi=edi, common=COMMON, pht=pht, stl=stl)
    t0 = time.time()
    # binsec runs under QEMU user-mode in a chroot of the pinned amd64 image: under Rosetta it hangs
    # at its first solver call (oracle/docker/Dockerfile.haunted_qemu). The chroot needs /proc and
    # /dev for the amd64 handler, hence SYS_ADMIN for the two mounts.
    (HERE / "build").mkdir(exist_ok=True)
    (HERE / "build" / f"{pid}.sh").write_text(script)
    wrapper = ("mount -t proc proc /x86root/proc && mount --rbind /dev /x86root/dev && "
               f"chroot /x86root /bin/bash /work/build/{pid}.sh")
    p = subprocess.run(["docker", "run", "--rm", "--platform", "linux/arm64", "--cap-add", "SYS_ADMIN",
                        "--security-opt", "apparmor=unconfined", "-v", f"{HERE}:/x86root/work",
                        IMAGE, "sh", "-c", wrapper], capture_output=True, text=True,
                       timeout=TIMEOUT_S + 300)
    dt = time.time() - t0
    out = p.stdout + p.stderr
    code = None
    for line in out.splitlines():
        if line.startswith("=== exit "):
            code = int(line.split()[-1])
    hout = out.split("=== haunted", 1)[-1]
    verdict, reason = run_verdict(code, hout)
    (RES / "logs").mkdir(parents=True, exist_ok=True)
    (RES / "logs" / f"{pid}.{cfg}.log").write_text(out)
    el = re.findall(r"Elapsed time:\s*([0-9.]+)", hout)
    viol = re.findall(r"\[Violation\][^\n]*\n[^\n]*Address \(([0-9a-f]+)", hout)
    crash = re.findall(r"Fatal error: exception (.*)", hout)
    return {"port": pid, "config": cfg, "spectre_pht": pht, "spectre_stl": stl, "exit": code,
            "verdict": verdict, "reason": reason, "violation_at": viol,
            "haunted_seconds": float(el[-1]) if el else None, "wall_seconds": round(dt, 1),
            **({"crash": crash[-1][:200]} if crash else {})}


def main(argv: list[str]) -> int:
    pids = argv or list(PORTS_META)
    RES.mkdir(parents=True, exist_ok=True)
    runs_path = RES / "runs.jsonl"
    old = [json.loads(l) for l in runs_path.read_text().splitlines()] if runs_path.exists() else []
    runs = [r for r in old if r["port"] not in pids]
    for pid in pids:
        for cfg in CONFIGS:
            r = run_one(pid, cfg)
            print(json.dumps(r))
            runs.append(r)
    runs.sort(key=lambda r: (list(PORTS_META).index(r["port"]), list(CONFIGS).index(r["config"])))
    runs_path.write_text("".join(json.dumps(r) + "\n" for r in runs))
    by = {(r["port"], r["config"]): r for r in runs}
    rows = []
    for pid, (mid, cls, is_v4) in PORTS_META.items():
        if (pid, "nospec") not in by:
            continue
        scored = "stl" if is_v4 else "pht"
        s, n = by[(pid, scored)], by[(pid, "nospec")]
        v, why = sample_verdict((s["verdict"], s["reason"]), (n["verdict"], n["reason"]))
        if v == "unrunnable" and s.get("crash"):
            why = "Haunted exception: " + s["crash"]
        rows.append({"id": mid, "port": pid, "class": cls, "verdict": v, "why": why,
                     "scored_config": scored,
                     "runs": {c: {k: by[(pid, c)].get(k) for k in
                                  ("verdict", "exit", "violation_at", "haunted_seconds", "wall_seconds")}
                              for c in CONFIGS if (pid, c) in by},
                     "image": VERSIONS["haunted"]["image"]})
    (RES / "haunted.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
