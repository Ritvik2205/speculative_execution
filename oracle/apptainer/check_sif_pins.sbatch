#!/bin/bash
# check_sif_pins.sbatch: what is inside each Spectector .sif on the cluster.
# For every .sif given: its sha256, its labels, and, from inside it, the Ciao
# commit, the Z3 version and a sha256 for every file of the spectector,
# muasm_translator and concolic bundles, and of the built binaries. Compare the output against the pinned
# images with oracle/apptainer/compare_sif_pins.py (on the Mac).
#   sbatch --propagate=NONE oracle/apptainer/check_sif_pins.sbatch <a.sif> [b.sif ...]
#SBATCH --job-name=sif_pins
#SBATCH --partition=Teaching
#SBATCH --cpus-per-task=1
#SBATCH --mem=4000
#SBATCH --time=00:30:00
#SBATCH --output=sif_pins_%j.out
set -uo pipefail
echo "node: $(hostname)  date: $(date -Is)  apptainer: $(apptainer --version)"
for sif in "$@"; do
  echo "=== SIF $sif"
  echo "mtime: $(stat -c %y "$sif")  size: $(stat -c %s "$sif")"
  echo "sha256: $(sha256sum "$sif" | cut -d' ' -f1)"
  echo "--- labels"
  apptainer inspect --labels "$sif" 2>&1 | head -20
  echo "--- inside"
  apptainer exec --cleanenv "$sif" bash -c '
    export HOME=/tmp
    echo "ciao_commit: $(git -C /opt/ciao rev-parse HEAD 2>/dev/null || echo none)"
    echo "z3: $(/usr/local/bin/z3 --version 2>/dev/null)"
    echo "spectector_git: $(git -C /root/ciao/spectector rev-parse HEAD 2>/dev/null || echo none)"
    for b in concolic muasm_translator spectector; do
      (cd /root/ciao/$b && find . -path ./.git -prune -o -type f -not -name FETCHED_BUNDLE -print | sort | xargs sha256sum | sed "s|^|FILE $b |")
    done
    for f in /root/ciao/build/bin/* /opt/ciao/build/bin/* /usr/local/bin/z3 /usr/local/bin/run-spectector; do
      [ -f "$f" ] && sha256sum "$f" | sed "s|^|BIN |"
    done' 2>&1
done
echo "=== done"
