# Train on v58 and test on real functions

Type: task
Status: done 2026-12-28; primary model passes the registered test, but misses most leaking functions as shipped
Label: wayfinder:task
Map: ../map.md

## Question

Does a graph model trained on v58 (ticket 67) read the speculation window in real compiled functions, or only opcodes and fence position?

## Plan

`docs/prereg/2026-11-30-agreement-rules.md`, "2026-12-28: training on v58 and the test on real functions".

## Found while drafting

read_by: agent (Claude); not reviewed by a person. `assets/67-graph-input-collisions.py`, no model involved.

- The graph model gets the same input for a correct mask and a too wide one, in 199 of 199 v58 pairs. The graph holds no constants. Those rows would have entered training as equal inputs with opposite labels.
- Constants alone would not settle it: the table size that decides whether a mask is narrow enough is not in the code.
- Every fence contrast gives different inputs.
- `mask_wide` is therefore left out of training in the plan. The gate still passes without it.

## Order of work

1. `python3 -m v58.detect.data` writes the files (done; not committed).
2. `bash v58/detect/submit.sh check`: one seed of the primary model.
3. `bash v58/detect/submit.sh rest`: the other 29. Fetch with the rsync line in the script.
4. `python3 -m v58.detect.report freeze`, commit `freeze.json`.
5. `python3 -m v58.detect.data real`, `bash v58/detect/submit.sh score`, fetch, `python3 -m v58.detect.report score`.

Checked on the Mac (2026-12-28): all three kinds of run train for two epochs on 256 rows, and each checkpoint reproduces its validation accuracy. No row reaches the node or edge limit, and no training pair has equal inputs.

## Result (2026-12-28)

read_by: agent (Claude); not reviewed by a person. Full tables: `v58/detect/RESULTS.md`; reading: the result note under the prereg section.

- Fence pairs of real functions: primary 0.846 balanced, best position rule 0.724, shortcut model 0.524. All three conditions hold.
- Leaking functions as shipped, without a fence: 3.6 of 16 found at 1% flagged; parent view 0.519. Median score 0.047, against 0.957 for the same functions with a badly placed fence.
- Open: why unfenced real leaks score low. The likely cause (unfenced compiled-style training rows are mostly assumed SAFE) is not tested. The real functions have now been scored once and are not for tuning; work on this is judged on the v58 test part.
