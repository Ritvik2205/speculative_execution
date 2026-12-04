#!/bin/bash
# PROTOTYPE, throwaway. Ticket: "Coverage on 20 stratified groups"
# (.scratch/revizor-harness-adapter/issues/07-coverage-sample.md).
#
# Same harness and rules as run.sh (ticket 06 answer): prefetchers off on the pinned core via
# MSR 0x1A4 (restored on exit), SMT must be off, SSBD via prctl, one shared entry, PROCS fresh
# processes per program/test/seed, calibration with each test's own schedule.
# Runs original + fence_all of every group lift.py found wrappable (build_cov/*.plan), test 2 and
# test 1, SEEDS seeds x PROCS processes. Kocher positive control at the start AND end of the boot.
#
# On the Mac: LIFT_BUILD=build_cov python3 lift.py samples_cov/<cls>/<group>   (done per group)
# Ship:  rsync -a --exclude bin --exclude out oracle/revizor_adapter_PROTOTYPE oracle/poc_harness_PROTOTYPE i5:~/adapter_proto/
# Run:   ssh -t i5 'bash ~/adapter_proto/revizor_adapter_PROTOTYPE/cov_run.sh'
# Wall time: about 3 minutes per wrappable group at SEEDS=5 PROCS=20.
set -uo pipefail
cd "$(dirname "$0")"
SEEDS=${SEEDS:-5}
CPU=${CPU:-2}
ROUNDS=${ROUNDS:-200}
PROCS=${PROCS:-20}
OUT=out/cov_$(date +%y%m%d_%H%M%S)
mkdir -p "$OUT" bin_cov

if [ -r /sys/devices/system/cpu/smt/active ] && [ "$(cat /sys/devices/system/cpu/smt/active)" != 0 ]; then
  echo "SMT is active. Turn it off first: echo off | sudo tee /sys/devices/system/cpu/smt/control"; exit 1
fi

PF_MSR=0x1a4
sudo modprobe msr || { echo "modprobe msr failed"; exit 1; }
PF_ORIG=$(sudo rdmsr -p "$CPU" -0 $PF_MSR) || { echo "rdmsr failed"; exit 1; }
restore_pf() { sudo wrmsr -p "$CPU" $PF_MSR "0x$PF_ORIG" && echo "prefetch MSR restored to 0x$PF_ORIG: now 0x$(sudo rdmsr -p "$CPU" -0 $PF_MSR)"; }
trap restore_pf EXIT
sudo wrmsr -p "$CPU" $PF_MSR "$(printf 0x%x $((16#$PF_ORIG | 0xf)))" || { echo "wrmsr failed"; exit 1; }
PF_NOW=$(sudo rdmsr -p "$CPU" -0 $PF_MSR)
[ "$((16#$PF_NOW & 0xf))" = 15 ] || { echo "prefetchers not off: 0x$PF_NOW"; exit 1; }

PLANS=$(ls build_cov/*_original.plan 2>/dev/null)
[ -n "$PLANS" ] || { echo "no wrappable groups in build_cov/"; exit 1; }
{
  echo "date: $(date -u)"
  echo "prefetch_msr_0x1a4_cpu$CPU: before 0x$PF_ORIG  during 0x$PF_NOW"
  echo "uname: $(uname -srm)  microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
  echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
  echo "smt_active: $(cat /sys/devices/system/cpu/smt/active)  governor: $(cat /sys/devices/system/cpu/cpu$CPU/cpufreq/scaling_governor 2>/dev/null)"
  echo "ac_online: $(cat /sys/class/power_supply/AC*/online 2>/dev/null || echo unknown)"
  echo "adapter_sha: $(sha1sum adapter.c | cut -c1-12)  build_cov_sha: $(cat build_cov/*.plan build_cov/*.S | sha1sum | cut -c1-12)"
  echo "cc: $(cc --version | head -1)"
  echo "rounds: $ROUNDS  seeds: $SEEDS  procs_per_seed: $PROCS  groups: $(echo "$PLANS" | wc -l)"
  for f in spectre_v1 spectre_v2 spec_store_bypass; do echo "sysfs_$f: $(cat /sys/devices/system/cpu/vulnerabilities/$f)"; done
} | tee "$OUT/env.txt"
cp build_cov/*.lift.json "$OUT/" 2>/dev/null

seed() { od -An -N8 -tu8 /dev/urandom | tr -d ' '; }
kocher() {
  for s in $(seq 1 "$SEEDS"); do
    for t in 2 1; do
      ../poc_harness_PROTOTYPE/bin/v1_kocher01 --name "v1_kocher01_$1" --class v1 --test $t --cpu "$CPU" --seed "$(seed | cut -c1-9)" >> "$OUT/kocher.jsonl"
    done
  done
}

for p in $PLANS; do
  tag=$(basename "$p" _original.plan)
  for v in original fence_all; do
    [ -f "build_cov/${tag}_$v.S" ] || continue
    cc -O1 -o "bin_cov/${tag}_$v" adapter.c "build_cov/${tag}_$v.S" || { echo "BUILD FAILED ${tag}_$v"; exit 1; }
  done
done
( cd ../poc_harness_PROTOTYPE && mkdir -p bin && cc -O1 -o bin/v1_kocher01 harness.c gadgets/v1_kocher01.S -lm ) || { echo "BUILD FAILED kocher"; exit 1; }

kocher start
for p in $PLANS; do
  tag=$(basename "$p" _original.plan)
  echo "$(date -u +%T) $tag"
  for s in $(seq 1 "$SEEDS"); do
    for v in original fence_all; do
      [ -x "bin_cov/${tag}_$v" ] || continue
      for t in 2 1; do
        for q in $(seq 1 "$PROCS"); do
          "bin_cov/${tag}_$v" --name "$tag/$v" --plan "build_cov/${tag}_$v.plan" --test "$t" --cpu "$CPU" --rounds "$ROUNDS" --seed "$(seed)" \
            | sed "s/^{/{\"rep\":$s,\"proc\":$q,\"procs\":$PROCS,/" >> "$OUT/adapter.jsonl"
        done
      done
    done
  done
done
kocher end

echo
echo "== Kocher positive control (start / end of boot) =="
python3 - "$OUT/kocher.jsonl" <<'EOF'
import json, sys, collections
c = collections.Counter()
for l in open(sys.argv[1]):
    r = json.loads(l); c[(r['gadget'], r['test'], r['verdict'])] += 1
for k, n in sorted(c.items()): print(f"  {k[0]:<18} test {k[1]}  {k[2]:<12} x{n}")
EOF
python3 score.py "$OUT/adapter.jsonl" > "$OUT/score.txt"
python3 cov_report.py "$OUT" | tee "$OUT/coverage.txt"
echo "raw: $(pwd)/$OUT"
