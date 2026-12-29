#!/bin/bash
# Slurm jobs for the ten graph models of v59. Run on the Mac from the repo root, with the cluster reachable:
#   bash v59/detect/submit.sh
# Settings are those of the v58 primary (v58/detect/submit.sh, arm graph). Each job also scores the development items.
# Fetch:  rsync -a --include='v59_*/' --include='v59_*/*.json' --include='v59_*/*.jsonl' --include='v59_*/*.sha256' \
#              --exclude='*' icf:speculative_execution/eval/cluster_out/ eval/cluster_out/
set -euo pipefail
LANES="${LANES:-4}"
D=oracle/build/v59/detect
[ -s "$D/train_s0.jsonl" ] && [ -s "$D/items_dev.jsonl" ] || { echo "run  python3 -m v59.detect.data  first" >&2; exit 2; }
grep -q '^\*\*The gate passes\*\*' v59/REPORT.md || { echo "the gate has not passed" >&2; exit 2; }
ssh -o BatchMode=yes icf "mkdir -p speculative_execution/$D speculative_execution/v58/detect"
rsync -a "$D/" "icf:speculative_execution/$D/"
# only the code these jobs run; every file is named, nothing on the cluster is deleted
rsync -aR v54/train_gine_v38.py v54/gine_classifier_v38.py v54/pdg_builder.py v54/inline_features.py v54/strip_boilerplate.py \
  spec/isa_spec.py spec/spec_pdg_builder.py spec/x86_64.json spec/base.json spec/arm64.json spec/riscv.json \
  eval/pairs/score_gine.py eval/pairs/train_gine_pairs.py eval/score_hwlabel_variants.py eval/cluster/train.sbatch \
  v58/detect/score_gine.py icf:speculative_execution/
ssh -o BatchMode=yes icf "LANES=$LANES bash -s" <<'R'
set -euo pipefail
cd ~/speculative_execution
D=$PWD/oracle/build/v59/detect          # train.sbatch does not copy oracle/build to the node
RUNS=$PWD/eval/cluster_out
declare -a prev; i=0
for s in 0 1 2 3 4 5 6 7 8 9; do
  [ ! -e "$RUNS/v59_graph_s$s/gine_best.pt" ] || { echo "v59_graph_s$s exists, skipped"; continue; }
  own="--train $D/train_s$s.jsonl --val $D/val_s$s.jsonl"
  # the validation file stands in for the test file
  cmd="python3 -u v54/train_gine_v38.py --train-data $D/train_s$s.jsonl --val-data $D/val_s$s.jsonl --test-data $D/val_s$s.jsonl \
--select balanced --use-spec-builder --seed $s --output-dir \$OUT --viz-dir \$OUT --epochs 60 --patience 10 \
--hidden-dim 128 --num-layers 3 --jk-mode cat --batch-size 32 --lr 1e-3 --cfg-control-edges \
&& (cd \$OUT && sha256sum gine_best.pt > checkpoint.sha256)"
  for t in val_s$s items_dev; do cmd="$cmd && python3 -u v58/detect/score_gine.py --checkpoint \$OUT/gine_best.pt $own --items $D/$t.jsonl --out \$OUT/scores_${t%_s$s}.jsonl"; done
  lane=$((i % LANES)); dep=""
  [ -n "${prev[$lane]:-}" ] && dep="--dependency=afterany:${prev[$lane]}"
  # CMD holds spaces but no commas: --export splits at commas
  id=$(sbatch --parsable --propagate=NONE $dep --export=ALL,TAG="v59_graph",SEED="$s",CMD="set -e; export PYTHONHASHSEED=0 && $cmd" eval/cluster/train.sbatch)
  prev[$lane]=$id; i=$((i + 1))
  echo "lane $lane  v59_graph_s$s  job $id"
done
R
