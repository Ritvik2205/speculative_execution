#!/bin/bash
# Score the 40 GINE checkpoints of the panel on both real-function pair sets, one job per checkpoint. Run on
# the Mac, with the cluster reachable:   bash eval/verified/real_functions/submit_gine.sh
# The first job is the test: the others start only if it succeeds and are cancelled if it fails.
# Then:  rsync -a 'icf:speculative_execution/eval/cluster_out/rf_*' eval/cluster_out/
#        python3 -m eval.verified.real_functions score; python3 -m eval.verified.real_functions score early
set -eu
D=oracle/build/func_v1
for f in real_function_pairs.jsonl real_function_pairs_early.jsonl; do
  [ -s "$D/$f" ] || { echo "$D/$f is missing: run  python3 -m eval.verified.real_functions pairs [early]" >&2; exit 2; }
done
ssh icf "mkdir -p speculative_execution/$D"
rsync -a $D/real_function_pairs.jsonl $D/real_function_pairs_early.jsonl "icf:speculative_execution/$D/"
# PYTHONHASHSEED=0 and --acc-tol 0.005 are the settings these checkpoints were trained and scored with
# (eval/cluster/submit_v57_pairs_chain.sh); without the first, 4 of 40 miss their recorded test accuracy.
# train.sbatch does not copy oracle/build to the node, so the pairs are read from the shared home directory
ssh icf 'bash -s' <<'R'
set -eu
cd ~/speculative_execution
D=$PWD/oracle/build/func_v1 DEP=
for a in v57_plain v57_cfg v2_labels v2_pairwise; do for s in 0 1 2 3 4 5 6 7 8 9; do
  id=$(sbatch --parsable --propagate=NONE $DEP --export=ALL,TAG=rf_$a,SEED=$s,CMD="export PYTHONHASHSEED=0 && python3 -u eval/pairs/score_gine.py --checkpoint $PWD/eval/cluster_out/${a}_s$s/gine_best.pt --train-data v57/data/v57_leak_train.jsonl --test-data v57/data/v57_leak_test.jsonl --pairs $D/real_function_pairs.jsonl $D/real_function_pairs_early.jsonl --acc-tol 0.005 --out \$OUT/pair_scores.jsonl" eval/cluster/train.sbatch)
  echo "$id rf_${a}_s$s"
  [ -n "$DEP" ] || DEP="--dependency=afterok:$id --kill-on-invalid-dep=yes"
done; done
R
