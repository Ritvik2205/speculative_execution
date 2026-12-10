#!/bin/bash
# Second Spectector run on the injected-pair programs (prereg section 2, step 2).
# Same command as the first run (oracle/spectector_oracle.py, upstream path):
#   timeout -s KILL 300 run-spectector X.s -a noninter --conf-file X.conf --stats X.json
# with stdout kept this time. One tar staged to node-local scratch, 4 programs at a time.
#
#   python3 -m oracle.audit.spectector_rerun bundle --out ~/specexec_jobs/spec_rerun --shards 40  # on the Mac
#   rsync -a ~/specexec_jobs/spec_rerun/ icf:specexec_jobs/spec_rerun/
#   rsync -a oracle/audit/spectector_rerun.sbatch icf:speculative_execution/oracle/audit/
#   ssh icf 'cd speculative_execution && sbatch --propagate=NONE --array=0-39%8 oracle/audit/spectector_rerun.sbatch'
#   # results: ~/speculative_execution/eval/cluster_out/spec_rerun/<stem>.{json,out,rc}
#SBATCH --job-name=spec_rerun
#SBATCH --partition=Teaching
#SBATCH --mem=16000
#SBATCH --time=04:00:00
#SBATCH --cpus-per-task=4
#SBATCH --output=eval/cluster_out/%x_%A_%a.out
set -euo pipefail
REPO="${REPO:-$HOME/speculative_execution}"
JOBS="${JOBS:-$HOME/specexec_jobs/spec_rerun}"
TIMEOUT="${TIMEOUT:-300}"   # seconds per program
SIF="${SPECEXEC_SPECTECTOR_SIF:-$REPO/oracle/apptainer/spectector.sif}"
SHARD=$(printf "%03d" "$SLURM_ARRAY_TASK_ID")
[ -r "$SIF" ] || { echo "FATAL: sif not readable: $SIF" >&2; exit 1; }
[ -r "$JOBS/shard_$SHARD.txt" ] || { echo "FATAL: no shard list $JOBS/shard_$SHARD.txt" >&2; exit 1; }

SCRATCH="/disk/scratch/${USER}/spec_rerun_${SLURM_ARRAY_JOB_ID}_${SLURM_ARRAY_TASK_ID}"
trap 'rm -rf "$SCRATCH"' EXIT
mkdir -p "$SCRATCH/w"
cp "$SIF" "$SCRATCH/spectector.sif"
sed 's/$/.s/' "$JOBS/shard_$SHARD.txt" > "$SCRATCH/names"; sed 's/$/.conf/' "$JOBS/shard_$SHARD.txt" >> "$SCRATCH/names"
tar -xf "$JOBS/programs.tar" -C "$SCRATCH/w" -T "$SCRATCH/names"
echo "host=$(hostname) shard=$SHARD timeout=$TIMEOUT programs=$(wc -l < "$JOBS/shard_$SHARD.txt") sif=$(sha256sum "$SCRATCH/spectector.sif" | cut -c1-16)"

run_one() {
  st="$1"
  apptainer exec --bind "$SCRATCH/w:/work" "$SCRATCH/spectector.sif" bash -c \
    "cd /work && rm -f $st.json; timeout -s KILL $TIMEOUT run-spectector $st.s -a noninter --conf-file $st.conf --stats $st.json > $st.out 2>&1; echo \$? > $st.rc"
}
export -f run_one; export SCRATCH TIMEOUT
xargs -P 4 -I{} bash -c 'run_one {}' < "$JOBS/shard_$SHARD.txt"

DEST="${DEST:-$REPO/eval/cluster_out/spec_rerun}"
mkdir -p "$DEST"
cd "$SCRATCH/w"
tar -cf "$DEST/shard_$SHARD.tar" $(sed 's/$/.rc/' "$JOBS/shard_$SHARD.txt") \
  $(for st in $(cat "$JOBS/shard_$SHARD.txt"); do for e in json out; do [ -e "$st.$e" ] && echo "$st.$e"; done; done)
echo "done shard=$SHARD -> $DEST/shard_$SHARD.tar"
