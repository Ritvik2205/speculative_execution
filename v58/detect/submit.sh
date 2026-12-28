#!/bin/bash
# Slurm jobs for the graph models of v58. Run on the Mac from the repo root, with the cluster reachable:
#   bash v58/detect/submit.sh check    one seed of the primary model
#   bash v58/detect/submit.sh rest     the other 29 runs, at most LANES at once
#   bash v58/detect/submit.sh score    after the freeze: score the v58 test part and the real functions, 30 jobs
# Fetch:  rsync -a --include='v58_*/' --include='v58_*/*.json' --include='v58_*/*.jsonl' --include='v58_*/*.sha256' \
#              --exclude='*' icf:speculative_execution/eval/cluster_out/ eval/cluster_out/
set -euo pipefail
WHAT="${1:?check, rest or score}"
LANES="${LANES:-4}"
D=oracle/build/v58/detect
[ -s "$D/train_s0.jsonl" ] || { echo "run  python3 -m v58.detect.data  first" >&2; exit 2; }
if [ "$WHAT" = score ]; then
  [ -s v58/detect/freeze.json ] && [ -s "$D/items_real.jsonl" ] || { echo "freeze first, then  python3 -m v58.detect.data real" >&2; exit 2; }
fi
ssh icf "mkdir -p speculative_execution/$D speculative_execution/v58/detect"
rsync -a "$D/" "icf:speculative_execution/$D/"
# only the code these jobs run; every file is named, nothing on the cluster is deleted
rsync -aR v54/train_gine_v38.py v54/gine_classifier_v38.py v54/pdg_builder.py v54/inline_features.py v54/strip_boilerplate.py \
  spec/isa_spec.py spec/spec_pdg_builder.py spec/x86_64.json spec/base.json spec/arm64.json spec/riscv.json \
  eval/pairs/score_gine.py eval/pairs/train_gine_pairs.py eval/score_hwlabel_variants.py eval/cluster/train.sbatch \
  v58/detect/score_gine.py icf:speculative_execution/
ssh icf "WHAT=$WHAT LANES=$LANES bash -s" <<'R'
set -euo pipefail
cd ~/speculative_execution
D=$PWD/oracle/build/v58/detect          # train.sbatch does not copy oracle/build to the node
RUNS=$PWD/eval/cluster_out
declare -a prev; i=0
for s in 0 1 2 3 4 5 6 7 8 9; do for a in graph nojump pairs; do
  first=no; [ "$a$s" = graph0 ] && first=yes
  [ "$WHAT" = check ] && [ $first = no ] && continue
  [ "$WHAT" = rest ] && [ $first = yes ] && continue
  own="--train $D/train_s$s.jsonl --val $D/val_s$s.jsonl"
  if [ "$WHAT" = score ]; then
    ck="$RUNS/v58_${a}_s$s/gine_best.pt"
    [ -s "$ck" ] || { echo "$ck is missing" >&2; exit 3; }
    cmd="(cd $RUNS/v58_${a}_s$s && sha256sum -c checkpoint.sha256)"
    for t in v58 real; do cmd="$cmd && python3 -u v58/detect/score_gine.py --checkpoint $ck $own --items $D/items_$t.jsonl --out \$OUT/scores_$t.jsonl"; done
  else
    [ ! -e "$RUNS/v58_${a}_s$s/gine_best.pt" ] || { echo "v58_${a}_s$s exists, skipped"; continue; }
    extra="--cfg-control-edges"
    [ $a = nojump ] && extra=""
    [ $a = pairs ] && extra="--cfg-control-edges --pair-data $D/pairs_s$s.jsonl"
    # the validation file stands in for the test file, so the v58 test part is not read here
    cmd="python3 -u v54/train_gine_v38.py --train-data $D/train_s$s.jsonl --val-data $D/val_s$s.jsonl --test-data $D/val_s$s.jsonl \
--select balanced --use-spec-builder --seed $s --output-dir \$OUT --viz-dir \$OUT --epochs 60 --patience 10 \
--hidden-dim 128 --num-layers 3 --jk-mode cat --batch-size 32 --lr 1e-3 $extra \
&& python3 -u v58/detect/score_gine.py --checkpoint \$OUT/gine_best.pt $own --items $D/val_s$s.jsonl --out \$OUT/scores_val.jsonl \
&& (cd \$OUT && sha256sum gine_best.pt > checkpoint.sha256)"
  fi
  lane=$((i % LANES)); dep=""
  [ -n "${prev[$lane]:-}" ] && dep="--dependency=afterany:${prev[$lane]}"
  # CMD holds spaces but no commas: --export splits at commas
  id=$(sbatch --parsable --propagate=NONE $dep --export=ALL,TAG="v58_$a",SEED="$s",CMD="set -e; export PYTHONHASHSEED=0 && $cmd" eval/cluster/train.sbatch)
  prev[$lane]=$id; i=$((i + 1))
  echo "lane $lane  v58_${a}_s$s  job $id"
done; done
R
