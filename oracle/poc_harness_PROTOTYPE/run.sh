#!/bin/bash
# PROTOTYPE, throwaway. Ticket: "Proof-of-concept harness design" (label-verification-replan 06).
# Builds one binary per gadget and runs test 1 and test 2 over fresh seeds.
# On the i5:   scp -r oracle/poc_harness_PROTOTYPE i5:~/poc_proto && ssh -t i5 'bash ~/poc_proto/run.sh'
# Touches nothing outside its own directory. Expected wall time: a few minutes.
set -uo pipefail
cd "$(dirname "$0")"
SEEDS=${SEEDS:-5}
CPU=${CPU:-2}
OUT=out/$(date +%y%m%d_%H%M%S)
mkdir -p "$OUT" bin

ARCH=""
[ "$(uname -s)" = Darwin ] && ARCH="-arch x86_64"   # smoke only: Rosetta is not evidence

{
  echo "date: $(date)"
  echo "uname: $(uname -srm)"
  echo "harness_sha: $(shasum harness.c | cut -c1-12)"
  echo "cc: $(cc --version | head -1)"
  if [ -r /proc/cpuinfo ]; then
    echo "cmdline: $(cat /proc/cmdline)"
    echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
    echo "microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
    echo "smt: $(cat /sys/devices/system/cpu/smt/control)"
    echo "pinned_cpu: $CPU  siblings: $(cat /sys/devices/system/cpu/cpu$CPU/topology/thread_siblings_list)"
    echo "governor: $(cat /sys/devices/system/cpu/cpu$CPU/cpufreq/scaling_governor 2>/dev/null)"
    echo "ac_online: $(cat /sys/class/power_supply/AC*/online 2>/dev/null || echo unknown)"
    for f in spectre_v1 spectre_v2 spec_store_bypass; do
      echo "sysfs_$f: $(cat /sys/devices/system/cpu/vulnerabilities/$f)"
    done
  fi
} | tee "$OUT/env.txt"

# gadget : class : what we expect (test1 / test2)
PLAN="
v1_kocher01:v1:not_broken/leak
v1_fenced:v1:not_broken/no_recovery
v1_broken:v1:broken/leak
v4_basic:v4:not_broken/leak
v4_fenced:v4:not_broken/no_recovery
"

for row in $PLAN; do
  g=${row%%:*}; rest=${row#*:}; cls=${rest%%:*}; expect=${rest#*:}
  cc $ARCH -O1 -o "bin/$g" harness.c "gadgets/$g.S" -lm || { echo "BUILD FAILED $g"; continue; }
  nm -n "bin/$g" | grep -E " _?(bound_line|array1_size|temp|train_per|ptr_slow|slot)$" > "$OUT/layout_$g.txt"
  for s in $(seq 1 "$SEEDS"); do
    "bin/$g" --name "$g" --class "$cls" --test 2 --cpu "$CPU"                >> "$OUT/results.jsonl"
    "bin/$g" --name "$g" --class "$cls" --test 1 --cpu "$CPU"                >> "$OUT/results.jsonl"
    # open question: does test 1 keep the flush of the bound (wider window, no training)?
    [ "$cls" = v1 ] && "bin/$g" --name "$g" --class "$cls" --test 1 --t1-flush 1 --cpu "$CPU" >> "$OUT/results.jsonl"
  done
  echo "expect $g test1/test2 = $expect" >> "$OUT/expect.txt"
done

echo
echo "gadget        class test spec_off               verdict  correct/guessed/bytes  (one line per run)"
python3 - "$OUT/results.jsonl" <<'EOF'
import json, sys
for l in open(sys.argv[1]):
    r = json.loads(l)
    print(f"{r['gadget']:<13} {r['class']:<5} {r['test']:<4} {r['speculation_off']:<22} {r['verdict']:<26} "
          f"{r['correct']}/{r['guessed']}/{r['bytes']}  p={r['p_chance']:.1e}  thr={r['thr']} ({r['hit_med']}/{r['miss_med']})")
EOF
echo
cat "$OUT/expect.txt"
echo "results: $(pwd)/$OUT/results.jsonl"
