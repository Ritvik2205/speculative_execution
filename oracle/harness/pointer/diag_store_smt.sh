#!/bin/bash
# Diagnostic, not a counted run: why the store-chase positive control recovers with SMT on as a
# plain user but recovered nothing in the launcher run (SMT off, mmap_min_addr 0, runuser).
# One sudo. Factorial over SMT {on, off} x mmap_min_addr {65536, 0} x cpu {2, 1}, SMT blocks in
# ABBA order; every process started through runuser as in the launcher; store and load chase
# controls, test 2, N processes per cell. Restores SMT and mmap_min_addr on exit.
#
#   ssh -t i5 'sudo bash ~/pointer_stage/diag_store_smt.sh'
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "run with sudo"; exit 1; }
U=${SUDO_USER:?run through sudo}
cd "$(dirname "$0")"
N=${N:-25}
OUT=out/diag_store_$(date +%y%m%d_%H%M%S)
as_user() { runuser -u "$U" -- "$@"; }
as_user mkdir -p "$OUT" diagbin
SMT0=$(cat /sys/devices/system/cpu/smt/control)
MMAP0=$(cat /proc/sys/vm/mmap_min_addr)
restore() {
  echo "$MMAP0" > /proc/sys/vm/mmap_min_addr
  [ "$SMT0" = on ] && echo on > /sys/devices/system/cpu/smt/control
  echo "restored: mmap_min_addr=$(cat /proc/sys/vm/mmap_min_addr) smt=$(cat /sys/devices/system/cpu/smt/control)" | as_user tee -a "$OUT/env.txt"
}
trap restore EXIT
{
  echo "date: $(date -u)"; echo "uname: $(uname -srm)  microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
  echo "smt_before: $SMT0  mmap_min_addr_before: $MMAP0  N: $N"
  echo "harness_sha: $(cat core/*.c core/*.h pointer/pointer.c | sha1sum | cut -c1-12)"
  for f in spectre_v1 spectre_v2 spec_store_bypass mds l1tf; do echo "sysfs_$f: $(cat /sys/devices/system/cpu/vulnerabilities/$f)"; done
} | as_user tee "$OUT/env.txt"

for c in pos_store_chase pos_load_chase; do
  b=pointer_$c
  as_user cc -O1 -no-pie -Wl,-Ttext-segment=0x40000000 -Wl,-z,noexecstack -Icore -o "diagbin/$b" \
    pointer/pointer.c core/core.c "programs/$b/victim.s" "programs/$b/syms.s" || exit 1
done

cell() {  # smt mmap cpu
  for i in $(seq 1 "$N"); do
    for c in pos_store_chase pos_load_chase; do
      b=pointer_$c
      as_user diagbin/$b --name "$c" --params "programs/$b/params.txt" --test 2 --cpu "$3" \
          --seed "$(od -An -N8 -tu8 /dev/urandom | tr -d ' ')" \
        | sed "s|^{|{\"smt\":\"$1\",\"mmap\":$2,\"cpu_req\":$3,\"i\":$i,|" | as_user tee -a "$OUT/runs.jsonl" > /dev/null \
        || echo "{\"smt\":\"$1\",\"mmap\":$2,\"cpu_req\":$3,\"i\":$i,\"id\":\"$c\",\"crashed\":1}" | as_user tee -a "$OUT/runs.jsonl" > /dev/null
    done
  done
}
setsmt() { echo "$1" > /sys/devices/system/cpu/smt/control; sleep 1; }
setmm() { echo "$1" > /proc/sys/vm/mmap_min_addr; }

# ABBA order so drift over time does not masquerade as an SMT effect
for smt in on off off on; do
  setsmt "$smt"
  for mm in 65536 0; do
    setmm "$mm"
    for cpu in 2 1; do
      echo "smt=$smt mmap=$mm cpu=$cpu"
      cell "$smt" "$mm" "$cpu"
    done
  done
done
echo "done: $OUT"
