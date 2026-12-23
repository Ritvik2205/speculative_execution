#!/bin/bash
# Score the 40 GINE checkpoints of the panel on the real-function pairs. Run on the Mac, with the
# cluster reachable:   bash eval/verified/real_functions/submit_gine.sh [edits] [early]     (default: both sets)
# Then:  rsync -a 'icf:speculative_execution/eval/cluster_out/rf*' eval/cluster_out/
#        python3 -m eval.verified.real_functions score; python3 -m eval.verified.real_functions score early
set -eu
[ $# -gt 0 ] || set -- edits early
for set in "$@"; do
  case $set in
    edits) P=oracle/build/func_v1/real_function_pairs.jsonl T=rf;;
    early) P=oracle/build/func_v1/real_function_pairs_early.jsonl T=rfe;;
    *) echo "unknown set $set" >&2; exit 2;;
  esac
  [ -s "$P" ] || { echo "$P is missing: run  python3 -m eval.verified.real_functions pairs $set" >&2; exit 2; }
  ssh icf "mkdir -p speculative_execution/$(dirname $P)"
  rsync -a "$P" "icf:speculative_execution/$P"
  ssh icf 'cd speculative_execution && for a in v57_plain v57_cfg v2_labels v2_pairwise; do for s in 0 1 2 3 4 5 6 7 8 9; do
    sbatch --propagate=NONE --export=ALL,TAG='$T'_$a,SEED=$s,CMD="python3 -u eval/pairs/score_gine.py --checkpoint $HOME/speculative_execution/eval/cluster_out/${a}_s$s/gine_best.pt --train-data v57/data/v57_leak_train.jsonl --test-data v57/data/v57_leak_test.jsonl --pairs '$P' --out \$OUT/pair_scores.jsonl" eval/cluster/train.sbatch
  done; done'
done
