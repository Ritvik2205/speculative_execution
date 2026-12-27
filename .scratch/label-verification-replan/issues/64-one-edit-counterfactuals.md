# One-edit counterfactuals of template leaks

Type: task
Status: claimed (built and staged on the Mac; amendment approved 2026-12-23; pilot run 2026-12-23 passed its criterion)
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

### 2026-12-23 (agent): pilot result, "works if" met

read_by: agent (Claude); not reviewed by a person.

Run `default_261223_071246` (i5, SMT off, 10 seeds), results in `oracle/harness/pointer/results/counterfactual_pilot/`. Load gate passed.

- 30 of 30 families count (criterion 25), and all 30 have a verified contrast in each of the three groups (criterion 25).
- 269 of 270 variants have the predicted verdict: `cut_transmit`, `cut_access`, `fence_pre`, `fence_mid` and `mask_ok` 30/30 safe; `fence_post`, `mask_wide` and `mask_reg` 30/30 leak; `rewire_off` 29/30 leak.
- The exception, `g3_benign_realized_5522/rewire_off`, crashed in all 20 processes and has no label. Cause: the edited store goes through a negative pointer, to the top page, which the emulator backs and the i5 process cannot map. `replay_rounds` now rejects such addresses.
- Not shown: the prediction rule is right on every variant that ran, so this set tests whether a detector reads data flow and position. It cannot show that a learned detector beats that rule (amendment item 10).

Next, by amendment item 8: the same procedure on every chain. 

### 2026-12-23 (agent): new-chain batch (65 bodies)

read_by: agent (Claude); not reviewed by a person.

`oracle/harness/pointer/results/template_batch3_newchain/`: 59 of 65 are template leaks, 4 show no leak, 1 flaky, 1 broken. Each brings a chain not in batches 1 and 2, so there are now 85 + 59 = 144 distinct leak chains. This passes the 100-chain count of "the sure-gadget set". The same target also asks for 30 independent origins, and by amendment 2026-12-23, item 3, realised bodies are one origin, so that part is not met.


### 2026-12-27 (agent): every chain, with fences in the gate: "works if" met

read_by: agent (Claude); not reviewed by a person.

Run `default_261227_081001`, results in `oracle/harness/pointer/results/counterfactual_allchains/`. 144 of 144 families count. Every variant predicted to leak did, the three gate fences included (144 of 144 each); every variant predicted safe was, except one flaky `cut_transmit` (`g3_benign_realized_12190`), which has no label. A position-and-data-flow rule therefore still explains every labelled variant. Full result: prereg 2026-12-24, item 9. The rows are in v58 (ticket 67).
