#!/bin/bash
# Launch the non-PHT label top-up on the i5 (ticket "Cross-tool agreement audit on the pairs",
# prereg amendment 2026-12-17, third).
# The owner runs it:   ssh -t i5 'sudo bash ~/rvzr_classtopup/launch.sh'
# Loads the executor module (rebuilding it for the running kernel only if needed), checks both
# plans, then runs phase s (the pre-registered sample: 100 pairs per class for L1TF, MDS and
# SPECTRE_V4, 519 programs, about 96 h) and phase c (12 Revizor control programs, about 2 h)
# back to back, 7 replays each, SMT on, detached in tmux session "classtopup". Resumable: run
# this again. Writes only under ~/rvzr_classtopup/.
set -uo pipefail
[ "$EUID" -eq 0 ] || { echo "run with sudo"; exit 1; }
U="${SUDO_USER:-ritvik}"; H="/home/$U"; ROOT="$H/rvzr_classtopup"; KM="$H/sca-fuzzer/rvzr/executor_km"

for s in flake mds_ab v1topup classtopup; do
  if tmux has-session -t "$s" 2>/dev/null; then echo "ABORT: tmux session '$s' is running"; exit 1; fi
done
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
echo "executor .ko md5: $(md5sum "$KM/rvzr_executor.ko" | cut -d' ' -f1) (labels used 981bce4b...)"

PY="$H/sca-fuzzer/venv/bin/python"
for ph in s c; do
  "$PY" "$ROOT/flake_rerun.py" run --root "$ROOT/$ph" --preflight-only \
    || { echo "ABORT: phase $ph preflight problems, see $ROOT/$ph/preflight.json"; exit 1; }
done
RUN="$PY $ROOT/flake_rerun.py run --arms smt_on --max-reps 7"
tmux new-session -d -s classtopup \
  "systemd-inhibit --what=sleep:idle:handle-lid-switch --why='non-PHT label top-up' \
   sh -c '$RUN --root $ROOT/s >> $ROOT/s/run.log 2>&1; $RUN --root $ROOT/c >> $ROOT/c/run.log 2>&1'; chown -R $U: $ROOT"
sleep 5
tmux has-session -t classtopup 2>/dev/null && echo "started. Progress: tail -f ~/rvzr_classtopup/s/run.log   (then c/run.log)"
