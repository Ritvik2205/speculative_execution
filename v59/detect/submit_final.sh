#!/bin/bash
# Score the final items with the frozen v59 and v58 primary models: ten Slurm jobs, one per seed.
#   bash v59/detect/submit_final.sh          (after  python3 -m v59.detect.final freeze  and  items)
set -euo pipefail
D=oracle/build/v59/detect
[ -s v59/detect/freeze.json ] && [ -s "$D/items_final.jsonl" ] || { echo "freeze and write the items first" >&2; exit 2; }
rsync -a "$D/items_final.jsonl" "icf:speculative_execution/$D/"
python3 -c "
import json
for k, v in json.load(open('v59/detect/freeze.json'))['checkpoints'].items(): print(f'{v}  {k}/gine_best.pt')" | \
  ssh -o BatchMode=yes icf 'cd speculative_execution/eval/cluster_out && sha256sum -c --quiet - && echo "all 20 checkpoints are the frozen ones"'
ssh -o BatchMode=yes icf 'bash -s' <<'R'
set -euo pipefail
cd ~/speculative_execution
B=$PWD/oracle/build; RUNS=$PWD/eval/cluster_out
for s in 0 1 2 3 4 5 6 7 8 9; do
  cmd="true"
  for v in v59 v58; do
    D=$B/$v/detect
    cmd="$cmd && python3 -u v58/detect/score_gine.py --checkpoint $RUNS/${v}_graph_s$s/gine_best.pt --train $D/train_s$s.jsonl --val $D/val_s$s.jsonl --items $B/v59/detect/items_final.jsonl --out \$OUT/scores_$v.jsonl"
  done
  id=$(sbatch --parsable --propagate=NONE --export=ALL,TAG="v59_final",SEED="$s",CMD="set -e; export PYTHONHASHSEED=0 && $cmd" eval/cluster/train.sbatch)
  echo "v59_final_s$s  job $id"
done
R
