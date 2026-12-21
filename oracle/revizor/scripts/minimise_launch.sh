#!/bin/bash
# Launch the Revizor minimiser on the i5 (prereg amendment 2026-12-20, "Revizor minimiser turns
# hardware violations into cores"). Pilot (5 groups) by default; ALL=1 for every group (only after
# the owner has seen the pilot, item 9). Same image as the top-up: SMT on (the top-up's arm),
# executor module as built for the running kernel. Detached in tmux session "minimiser"; resumable.
#   ssh -t i5 'sudo bash ~/minimiser_stage/minimise_launch.sh'
set -uo pipefail
[ "$EUID" -eq 0 ] || { echo "run with sudo"; exit 1; }
U="${SUDO_USER:-ritvik}"; H="/home/$U"; ROOT="$H/minimiser_stage"; KM="$H/sca-fuzzer/rvzr/executor_km"
for s in flake mds_ab v1topup classtopup minimiser; do
  if tmux has-session -t "$s" 2>/dev/null; then echo "ABORT: tmux session '$s' is running"; exit 1; fi
done
if ! grep -q '^rvzr_executor ' /proc/modules; then
  KO="$KM/rvzr_executor.ko"
  if [ "$(modinfo -F vermagic "$KO" 2>/dev/null | cut -d' ' -f1)" != "$(uname -r)" ]; then
    echo "rvzr_executor not built for $(uname -r); building"
    sudo -u "$U" env PWD="$KM" make -C "$KM" clean >/dev/null 2>&1 || true
    sudo -u "$U" env PWD="$KM" make -C "$KM"
    [ "$(modinfo -F vermagic "$KO" 2>/dev/null | cut -d' ' -f1)" = "$(uname -r)" ] || { echo "ABORT: module build failed"; exit 1; }
  fi
  insmod "$KO" || { echo "ABORT: insmod failed"; exit 1; }
fi
grep -q '^rvzr_executor ' /proc/modules || { echo "ABORT: rvzr_executor not loaded"; exit 1; }
[ "$(cat /sys/class/power_supply/A*/online 2>/dev/null | head -1)" = "1" ] || { echo "ABORT: not on AC power"; exit 1; }
[ "$(cat /sys/devices/system/cpu/smt/control)" = on ] || { echo "ABORT: SMT is not on (the top-up ran SMT on)"; exit 1; }
echo "executor .ko md5: $(md5sum "$KM/rvzr_executor.ko" | cut -d' ' -f1) (labels used 981bce4b...)"
PY="$H/sca-fuzzer/venv/bin/python3"
EXTRA=""; [ "${ALL:-0}" = 1 ] && EXTRA="--all"; [ "${REDO_TWINS:-0}" = 1 ] && EXTRA="--redo-twins"
chown -R "$U": "$ROOT"
tmux new-session -d -s minimiser \
  "systemd-inhibit --what=sleep:idle:handle-lid-switch --why='Revizor minimiser' \
   sh -c '$PY $ROOT/minimise_run.py --root $ROOT $EXTRA >> $ROOT/run.log 2>&1'; chown -R $U: $ROOT"
sleep 5
tmux has-session -t minimiser 2>/dev/null && echo "started. Progress: tail -f ~/minimiser_stage/run.log"
