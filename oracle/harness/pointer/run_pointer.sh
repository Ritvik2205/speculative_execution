#!/bin/bash
# Planted-pointer front end on the i5 (prereg amendment 2026-12-13, second to fourth). ONE sudo:
#
#   ssh -t i5 'sudo bash ~/pointer_stage/run_pointer.sh'                    # controls, then programs
#   ssh -t i5 'sudo PHASES=controls bash ~/pointer_stage/run_pointer.sh'    # the gate only
#
# Root only for: SMT off and vm.mmap_min_addr = 0 (only if a staged job needs page 0). Both are
# restored by the EXIT trap in this same root shell. Every binary is built and run as $SUDO_USER.
# Same-boot positive controls (one per transmit kind) run at the start and the end.
# Output: out/<boot>_<stamp>/{env.txt,runs.jsonl,build.jsonl,build.log}; scored on the Mac.
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "run with sudo (one prompt)"; exit 1; }
U=${SUDO_USER:?run through sudo}
cd "$(dirname "$0")"
SEEDS=${SEEDS:-5}
CPU=${CPU:-2}
PHASES=${PHASES:-all}
ONLY=${ONLY:-.}
BOOT=$(grep -qw "mitigations=off" /proc/cmdline && echo mitoff || echo default)
OUT=out/${BOOT}_$(date +%y%m%d_%H%M%S)
as_user() { runuser -u "$U" -- "$@"; }
as_user mkdir -p "$OUT" bin
seed() { od -An -N8 -tu8 /dev/urandom | tr -d ' '; }

SMT0=$(cat /sys/devices/system/cpu/smt/control)
MMAP0=$(cat /proc/sys/vm/mmap_min_addr)
restore() {
  echo "$MMAP0" > /proc/sys/vm/mmap_min_addr
  [ "$SMT0" = on ] && echo on > /sys/devices/system/cpu/smt/control
  echo "restored: mmap_min_addr=$(cat /proc/sys/vm/mmap_min_addr) smt=$(cat /sys/devices/system/cpu/smt/control)" | as_user tee -a "$OUT/env.txt"
}
trap restore EXIT
[ "$SMT0" = on ] && echo off > /sys/devices/system/cpu/smt/control
[ "$(cat /sys/devices/system/cpu/smt/active)" = 0 ] || { echo "SMT still active"; exit 1; }
PAGE0=$(python3 -c 'import json;print(int(any(j["needs_page0"] for j in json.load(open("jobs.json"))["jobs"])))')
[ "$PAGE0" = 1 ] && echo 0 > /proc/sys/vm/mmap_min_addr

{
  echo "date: $(date -u)"
  echo "boot: $BOOT  phases: $PHASES  only: $ONLY  seeds: $SEEDS"
  echo "cmdline: $(cat /proc/cmdline)"
  echo "uname: $(uname -srm)  microcode: $(grep -m1 microcode /proc/cpuinfo | cut -d: -f2-)"
  echo "cpu: $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2-)"
  echo "smt_before: $SMT0  smt_active: $(cat /sys/devices/system/cpu/smt/active)  pinned_cpu: $CPU  governor: $(cat /sys/devices/system/cpu/cpu$CPU/cpufreq/scaling_governor 2>/dev/null)"
  echo "mmap_min_addr_before: $MMAP0  during: $(cat /proc/sys/vm/mmap_min_addr)"
  echo "ac_online: $(cat /sys/class/power_supply/AC*/online 2>/dev/null || echo unknown)"
  echo "prefetch_msr_0x1a4: $(rdmsr -p "$CPU" 0x1a4 2>/dev/null || echo unread)  (normal state expected)"
  echo "cc: $(cc --version | head -1)"
  echo "staged_from: $(python3 -c 'import json;print(json.load(open("jobs.json"))["staged_from"])')"
  echo "harness_sha: $(cat core/*.c core/*.h pointer/pointer.c | sha1sum | cut -c1-12)"
  for f in spectre_v1 spectre_v2 spec_store_bypass; do echo "sysfs_$f: $(cat /sys/devices/system/cpu/vulnerabilities/$f)"; done
} | as_user tee "$OUT/env.txt"

jobs() {  # $1 = controls|programs|posctl
  python3 - "$1" "$ONLY" <<'EOF'
import json, re, sys
which, only = sys.argv[1], sys.argv[2]
for j in json.load(open("jobs.json"))["jobs"]:
    if not re.search(only, j["id"]) and which != "posctl":
        continue
    ctl = j["role"] is not None
    if which == "controls" and not ctl: continue
    if which == "programs" and ctl: continue
    if which == "posctl" and j["id"] not in ("pointer/pos_load_chase", "pointer/pos_store_chase"): continue
    print(j["id"] + "\t" + j["b"])
EOF
}

python3 -c 'import json;[print(j["id"]+"\t"+j["b"]) for j in json.load(open("jobs.json"))["jobs"]]' |
while IFS=$'\t' read -r id b; do
  if as_user cc -O1 -no-pie -Wl,-Ttext-segment=0x40000000 -Wl,-z,noexecstack -Icore -o "bin/$b" \
       pointer/pointer.c core/core.c "programs/$b/victim.s" "programs/$b/syms.s" >> "$OUT/build.log" 2>&1; then
    echo "{\"id\":\"$id\",\"build\":\"ok\"}"
  else
    echo "{\"id\":\"$id\",\"build\":\"failed\"}"
  fi
done | as_user tee "$OUT/build.jsonl" > /dev/null

tag() { sed "s|^{|{\"id\":\"$1\",\"phase\":\"$2\",\"boot\":\"$BOOT\",\"rep\":$3,|"; }
run_job() {  # id b phase
  local id=$1 b=$2 ph=$3
  [ -x "bin/$b" ] || return
  for s in $(seq 1 "$SEEDS"); do
    for t in 2 1; do
      as_user timeout 900 "bin/$b" --name "$id" --params "programs/$b/params.txt" --test $t --cpu "$CPU" --seed "$(seed)" \
        | tag "$id" "$ph" "$s" | as_user tee -a "$OUT/runs.jsonl" > /dev/null
      [ "${PIPESTATUS[0]}" = 0 ] || echo "{\"id\":\"$id\",\"phase\":\"$ph\",\"boot\":\"$BOOT\",\"rep\":$s,\"test\":$t,\"crashed\":1}" | as_user tee -a "$OUT/runs.jsonl" > /dev/null
    done
  done
}
phase() { jobs "$1" | while IFS=$'\t' read -r id b; do run_job "$id" "$b" "$2"; done; }

phase posctl posctl_start
phase controls controls
[ "$PHASES" = all ] && phase programs programs
phase posctl posctl_end
echo "done: $OUT"
