#!/bin/bash
# Launch the MDS one-boot replay experiment on the i5 (ticket "MDS one-boot replay experiment").
# The owner runs it:   ssh -t i5 'sudo bash ~/rvzr_mds_ab/launch.sh'
# Loads the executor module (rebuilding it for the running kernel if needed), checks the plan,
# then starts the run detached in tmux session "mds_ab". Resumable: run this again.
# Writes only under ~/rvzr_mds_ab/. Sets SMT on (as the labels were made) for the whole run.
# Expected time: about 8 hours worst case (200 filter runs + 48 contract runs).
set -uo pipefail
[ "$EUID" -eq 0 ] || { echo "run with sudo"; exit 1; }
U="${SUDO_USER:-ritvik}"; H="/home/$U"; ROOT="$H/rvzr_mds_ab"; KM="$H/sca-fuzzer/rvzr/executor_km"

if tmux has-session -t flake 2>/dev/null; then echo "ABORT: flake re-run still running"; exit 1; fi
if tmux has-session -t mds_ab 2>/dev/null; then echo "tmux session 'mds_ab' already running"; exit 1; fi
if ! grep -q '^rvzr_executor ' /proc/modules; then
  KO="$KM/rvzr_executor.ko"
  # The Makefile builds with M=$(PWD); sudo drops PWD, and its `| grep` hides a failed build.
  # So reuse a .ko already built for this kernel, else build with PWD set and check the result.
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

PY="$H/sca-fuzzer/venv/bin/python"
"$PY" "$ROOT/mds_replay_ab.py" run --root "$ROOT" --preflight-only || { echo "ABORT: preflight failed"; exit 1; }
tmux new-session -d -s mds_ab \
  "systemd-inhibit --what=sleep:idle:handle-lid-switch --why='MDS one-boot replay' \
   $PY $ROOT/mds_replay_ab.py run --root $ROOT --smt on >> $ROOT/run.log 2>&1; chown -R $U: $ROOT"
sleep 5
tmux has-session -t mds_ab 2>/dev/null && echo "started. Progress: tail -f ~/rvzr_mds_ab/run.log   (sudo tmux attach -t mds_ab)"
