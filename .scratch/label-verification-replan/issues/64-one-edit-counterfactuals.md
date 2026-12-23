# One-edit counterfactuals of template leaks

Type: task
Status: claimed (built and staged on the Mac; amendment approved 2026-12-23; hardware run pending)
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Can each hardware-verified PHT leak be turned into verified contrasts whose two sides have the same opcodes and length, so that a detector cannot score by counting opcodes or looking for a fence? Prereg amendment 2026-12-23.

## Notes

### 2026-12-23 (agent): generator, stage and scorer built; no hardware run

read_by: agent (Claude); not reviewed by a person.

Why: in all 673 batch 2 programs the leak and its fenced twin have the same body text (the fence is in the template's gate), and canonical cores count dead code.

- `gen/chain.py`: leak chain of a body. Batches 1 and 2: 673 template leaks, **85 distinct chains**. Batch 3: 65 new chains among 876 staged bodies (`batch3_newchain.jsonl`).
- `gen/counterfactual.py`: nine variants per parent, emulator-checked. 76 of 85 chains give all nine. The other nine lack a `cut_*` edit that stays fault-free, clear of the probe lines and independent of the plant.
- `oracle/harness/pointer/stage_counterfactual.py`: pilot stage, 30 families, 397 jobs, in `oracle/build/counterfactual_v1/stage` (gitignored). Every staged variant is byte-identical to the program the generator checked.
- `oracle/harness/pointer/score_counterfactual.py`: verdict per variant and verified contrasts. Its gate and family rules, run on batches 1 and 2, reproduce `score_template`'s 62 and 611 load leaks.
- Tests: `tests/gen/test_counterfactual.py`.

Steps:
1. `rsync -a oracle/build/counterfactual_v1/stage/ i5:~/cf_stage/`
2. `ssh -t i5 'sudo SEEDS=10 bash ~/cf_stage/run_pointer.sh'`
3. Copy `out/<run>/` and the stage's `jobs.json` into `oracle/harness/pointer/results/counterfactual_pilot/`, then `python3 -m oracle.harness.pointer.score_counterfactual oracle/harness/pointer/results/counterfactual_pilot`.
