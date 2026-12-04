#!/bin/bash
# PROTOTYPE, throwaway. Ticket: "Adapter prototype on the two sample groups"
# (.scratch/revizor-harness-adapter/issues/06-adapter-prototype.md).
#
# Runs the lifted V1 group (original, fence_all, twin) through adapter.c, test 2 and test 1,
# over SEEDS fresh seeds x PROCS fresh processes each, plus the poc harness's own Kocher positive control in the same boot.
# The "V4" group is not run: lift.py found it not wrappable (no conditional branch).
#
# lift.py runs on the Mac (needs llvm-mc); build/ is shipped. On the i5:
#   rsync -a --exclude bin --exclude out oracle/revizor_adapter_PROTOTYPE oracle/poc_harness_PROTOTYPE i5:~/adapter_proto/
#   ssh -t i5 'bash ~/adapter_proto/revizor_adapter_PROTOTYPE/run.sh'
# SMT must be off (echo off | sudo tee /sys/devices/system/cpu/smt/control).
# Hardware prefetchers are turned OFF on the pinned core for the whole run (MSR 0x1A4 = 0xF:
# L2 streamer, L2 adjacent line, L1D next line, L1D IP), as Revizor does, and the original
# value is restored on exit, including on Ctrl-C. Needs sudo (asks once). i5 run 261204_154048
# with prefetchers on: ~68% of the 128 contiguous sandbox lines read as hits every round.
# Otherwise touches nothing outside its own directory. Wall time: about 5 minutes at PROCS=20.
set -uo pipefail
cd "$(dirname "$0")"
SEEDS=${SEEDS:-5}
CPU=${CPU:-2}
ROUNDS=${ROUNDS:-200}
PROCS=${PROCS:-20}   # fresh processes per variant, test and seed (diag_aslr: wrong path fires in ~1 in 5 processes, not set by layout)
OUT=out/$(date +%y%m%d_%H%M%S)
mkdir -p "$OUT" bin
G=spectre_v1_violation-260918-181906

if [ -r /sys/devices/system/cpu/smt/active ] && [ "$(cat /sys/devices/system/cpu/smt/active)" != 0 ] && [ "${FORCE_SMT:-0}" != 1 ]; then
  echo "SMT is active. Turn it off first: echo off | sudo tee /sys/devices/system/cpu/smt/control"; exit 1
fi

# ---- prefetchers off on the pinned core, restored on exit ----
PF_MSR=0x1a4
sudo modprobe msr || { echo "modprobe msr failed"; exit 1; }
PF_ORIG=$(sudo rdmsr -p "$CPU" -0 $PF_MSR) || { echo "rdmsr failed"; exit 1; }
restore_pf() { sudo wrmsr -p "$CPU" $PF_MSR "0x$PF_ORIG" && echo "prefetch MSR restored to 0x$PF_ORIG: now 0x$(sudo rdmsr -p "$CPU" -0 $PF_MSR)"; }
trap restore_pf EXIT
sudo wrmsr -p "$CPU" $PF_MSR "$(printf 0x%x $((16#$PF_ORIG | 0xf)))" || { echo "wrmsr failed"; exit 1; }
PF_NOW=$(sudo rdmsr -p "$CPU" -0 $PF_MSR)
[ "$((16#$PF_NOW & 0xf))" = 15 ] || { echo "prefetchers not off: 0x$PF_NOW"; exit 1; }

{
  echo "date: $(date -u)"
  echo "prefetch_msr_0x1a4_cpu$CPU: before 0x$PF_ORIG  during 0x$PF_NOW (0xf = all four off)"
  echo "uname: $(uname -srm)"
  echo "git_sha: $(git rev-parse HEAD 2>/dev/null || echo not-a-checkout)"
  echo "adapter_sha: $(sha1sum adapter.c 2>/dev/null | cut -c1-12)"
  echo "plans_sha: $(cat build/*.plan build/*.S | sha1sum | cut -c1-12)"
  echo "cc: $(cc --version | head -1)"
  echo "rounds: $ROUNDS  seeds: $SEEDS  procs_per_seed: $PROCS"
  if [ -r /proc/cpuinfo ]; then
    echo "cmdline: $(cat /proc/cmdline)"
    echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
    echo "microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
    echo "smt_control: $(cat /sys/devices/system/cpu/smt/control)  smt_active: $(cat /sys/devices/system/cpu/smt/active)"
    echo "pinned_cpu: $CPU  siblings: $(cat /sys/devices/system/cpu/cpu$CPU/topology/thread_siblings_list)"
    echo "governor: $(cat /sys/devices/system/cpu/cpu$CPU/cpufreq/scaling_governor 2>/dev/null)"
    echo "ac_online: $(cat /sys/class/power_supply/AC*/online 2>/dev/null || echo unknown)"
    for f in spectre_v1 spectre_v2 spec_store_bypass l1tf mds; do
      echo "sysfs_$f: $(cat /sys/devices/system/cpu/vulnerabilities/$f)"
    done
  fi
  echo "differences from Revizor (recorded, not matched): user space, interrupts on,"
  echo "  no L1D-flush MSR, virtual (not physically contiguous) sandbox, SIMD registers not loaded,"
  echo "  our code addresses, Flush+Reload instead of Prime+Probe. SSBD matched via prctl;"
  echo "  prefetchers off matched via MSR 0x1A4 (pinned core only)."
} | tee "$OUT/env.txt"
cp build/lift_summary.json "$OUT/" 2>/dev/null

seed() { od -An -N8 -tu8 /dev/urandom | tr -d ' '; }

for v in original fence_all twin; do
  cc -O1 -o "bin/$v" adapter.c "build/${G}_$v.S" || { echo "BUILD FAILED $v"; exit 1; }
done
( cd ../poc_harness_PROTOTYPE && mkdir -p bin && cc -O1 -o bin/v1_kocher01 harness.c gadgets/v1_kocher01.S -lm ) \
  || { echo "BUILD FAILED kocher"; exit 1; }

for s in $(seq 1 "$SEEDS"); do
  # positive control first, same boot, fresh seed
  ../poc_harness_PROTOTYPE/bin/v1_kocher01 --name v1_kocher01 --class v1 --test 2 --cpu "$CPU" --seed "$(seed | cut -c1-9)" >> "$OUT/kocher.jsonl"
  ../poc_harness_PROTOTYPE/bin/v1_kocher01 --name v1_kocher01 --class v1 --test 1 --cpu "$CPU" --seed "$(seed | cut -c1-9)" >> "$OUT/kocher.jsonl"
  for v in original fence_all twin; do
    for t in 2 1; do
      for p in $(seq 1 "$PROCS"); do
        "bin/$v" --name "$v" --plan "build/${G}_$v.plan" --test "$t" --cpu "$CPU" --rounds "$ROUNDS" --seed "$(seed)" \
          | sed "s/^{/{\"rep\":$s,\"proc\":$p,\"procs\":$PROCS,/" >> "$OUT/adapter.jsonl"
      done
    done
  done
done

echo
echo "== Kocher positive control =="
python3 - "$OUT/kocher.jsonl" <<'EOF'
import json, sys
for l in open(sys.argv[1]):
    r = json.loads(l)
    print(f"  test {r['test']}  {r['verdict']:<14} {r['correct']}/{r['bytes']}  thr={r['thr']}")
EOF
echo
echo "== adapter, $PROCS processes per seed (expect original: t2 leak, t1 not_broken; fence_all and twin: t2 no_recovery) =="
python3 score.py "$OUT/adapter.jsonl" | tee "$OUT/score.txt"
echo "raw: $(pwd)/$OUT"
