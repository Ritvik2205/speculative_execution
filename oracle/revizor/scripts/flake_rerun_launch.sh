#!/bin/bash
# Launch the Revizor flake re-run on the i5 (ticket "Revizor flake re-run").
# The owner runs it:   ssh -t i5 'sudo bash ~/rvzr_flake/launch.sh'
# It loads the executor module (rebuilding it for the running kernel if needed),
# checks the plan, then starts the run detached in tmux session "flake".
# The run takes about 60 hours, is resumable (run this again), and writes only
# under ~/rvzr_flake/. It switches SMT on, then off, and restores the starting state.
set -uo pipefail
[ "$EUID" -eq 0 ] || { echo "run with sudo"; exit 1; }
U="${SUDO_USER:-ritvik}"; H="/home/$U"; ROOT="$H/rvzr_flake"; KM="$H/sca-fuzzer/rvzr/executor_km"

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
if tmux has-session -t flake 2>/dev/null; then echo "tmux session 'flake' already running"; exit 1; fi

PY="$H/sca-fuzzer/venv/bin/python"
"$PY" "$ROOT/flake_rerun.py" run --root "$ROOT" --preflight-only || { echo "ABORT: preflight problems, see $ROOT/preflight.json"; exit 1; }
tmux new-session -d -s flake \
  "systemd-inhibit --what=sleep:idle:handle-lid-switch --why='Revizor flake re-run' \
   $PY $ROOT/flake_rerun.py run --root $ROOT >> $ROOT/run.log 2>&1; chown -R $U: $ROOT"
sleep 5
tmux has-session -t flake 2>/dev/null && echo "started. Progress: tail -f ~/rvzr_flake/run.log   (sudo tmux attach -t flake)"
