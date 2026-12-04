#!/bin/bash
# PROTOTYPE, throwaway. Ticket: "Adapter prototype on the two sample groups", follow-up of
# i5 run 261204_171731: the original V1 program's wrong path fired in 3 of 10 processes.
# Question: does address layout (PIE + ASLR) decide that state?
#
# Calibration-only runs of the ORIGINAL program (no plants, test-2 replay schedule, 200 rounds):
#   arm aslr   : N_ASLR processes, normal address randomisation
#   arm noaslr : N_NOASLR processes under `setarch -R` (one fixed layout)
# A process is "active" if the emulator's wrong-path set 3 hits in >= 50 of 200 rounds
# (run 2: active 89-199, inactive 1-9). Addresses are recorded for the aslr arm.
# Same environment as run.sh: SMT off, prefetchers off on the pinned core (restored on exit).
#   ssh -t i5 'bash ~/adapter_proto/revizor_adapter_PROTOTYPE/diag_aslr.sh'
set -uo pipefail
cd "$(dirname "$0")"
CPU=${CPU:-2}
N_ASLR=${N_ASLR:-40}
N_NOASLR=${N_NOASLR:-20}
OUT=out/diag_aslr_$(date +%y%m%d_%H%M%S)
mkdir -p "$OUT" bin
P=build/spectre_v1_violation-260918-181906_original.plan

if [ "$(cat /sys/devices/system/cpu/smt/active)" != 0 ]; then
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

{
  echo "date: $(date -u)"
  echo "prefetch_msr_0x1a4_cpu$CPU: before 0x$PF_ORIG  during 0x$PF_NOW"
  echo "uname: $(uname -srm)  microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
  echo "smt_active: $(cat /sys/devices/system/cpu/smt/active)  governor: $(cat /sys/devices/system/cpu/cpu$CPU/cpufreq/scaling_governor)"
  echo "randomize_va_space: $(cat /proc/sys/kernel/randomize_va_space)"
  echo "adapter_sha: $(sha1sum adapter.c | cut -c1-12)  plan_sha: $(sha1sum $P | cut -c1-12)"
  echo "n_aslr: $N_ASLR  n_noaslr: $N_NOASLR"
} | tee "$OUT/env.txt"

cc -O1 -fPIE -pie -o bin/original adapter.c build/spectre_v1_violation-260918-181906_original.S || exit 1
setarch "$(uname -m)" -R true || { echo "setarch -R does not work here"; exit 1; }
file bin/original | grep -q "pie executable" || { echo "binary is not PIE: the aslr arm would not move code"; exit 1; }
seed() { od -An -N8 -tu8 /dev/urandom | tr -d ' '; }
# interleave the arms so drift over the run hits both equally
i=0; j=0
while [ $i -lt "$N_ASLR" ] || [ $j -lt "$N_NOASLR" ]; do
  if [ $i -lt "$N_ASLR" ]; then
    bin/original --name aslr --plan $P --test 2 --plants 0 --cpu "$CPU" --seed "$(seed)" >> "$OUT/diag.jsonl"; i=$((i+1))
  fi
  if [ $j -lt "$N_NOASLR" ]; then
    setarch "$(uname -m)" -R bin/original --name noaslr --plan $P --test 2 --plants 0 --cpu "$CPU" --seed "$(seed)" >> "$OUT/diag.jsonl"; j=$((j+1))
  fi
done
python3 diag_aslr.py "$OUT/diag.jsonl" | tee "$OUT/summary.txt"
echo "raw: $(pwd)/$OUT"
