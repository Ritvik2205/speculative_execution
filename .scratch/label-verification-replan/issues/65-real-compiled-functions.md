# Real compiled functions

Type: task
Status: claimed (amendment approved 2026-12-23; driver written, stage on the i5; run 2026-12-23 met its criterion)
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Do whole functions from shipped packages, with their own bounds check, leak on the i5, and does one fence stop each?

## Notes

### 2026-12-23 (agent): 49 distinct functions have a world in the emulator; no hardware run

read_by: agent (Claude); not reviewed by a person.

- `oracle/harness/func/corpus.py`, `census.py`, `lift.py`, `check_worlds.py`; tests `tests/harness_func`.
- 24,834 functions, 417 candidates, 144 wrappable (49 distinct names, 9 packages; 19 names with a memory bound). 85 of the 144 contain a stubbed call. Outputs are in `oracle/build/func_v1/` (gitignored, third-party text).
- `func-lift@1` called in-bounds cells the secret in some worlds. A test with a correct mask caught it; `@2` sweeps X. Nothing from `@1` was staged.
- Folders named `-O0-hoff` are not all -O0, by the last `-O` flag each file records: sqlite3 is -O2 in 218 of 218 files, lz4 in 15 of 16, and lua5.4 is -Os in 12 of 136. Older records that took the level from the folder name are wrong for those files.
- 190 kernel patch pairs in `eval/pairs/data/pairs_linux.jsonl` (105 x86-64) lost their labels and cannot be assembled. `realworld/rebuild_linux_asm.py` builds the x86-64 ones again and keeps a side only if its instructions equal the stored record.

### 2026-12-23 (agent): driver, stage and scorer; no hardware run

read_by: agent (Claude); not reviewed by a person.

- `func.c` (front end), `stage_func.py`, `score_func.py`, `smoke.sh`. The stage reuses the installed launcher unchanged: its `pointer/pointer.c` is the pht_v1 driver plus `func.c`, so the pht_v1 gate controls and the functions run on one boot.
- Checks: all 179 programs build and run a few calls in an x86-64 container without a crash (no timing, so no verdict); a parameter file read back gives a world that passes the full check.

Steps:
1. `ssh i5 'sudo -n /usr/local/sbin/specexec-pointer ~/func_stage 10'`
2. Copy `out/<run>/` and `jobs.json` into `oracle/harness/func/results/func_v1/`, then `python3 -m oracle.harness.func.score_func oracle/harness/func/results/func_v1`.

Next: the run; kernel addendum.

### 2026-12-23 (agent): kernel patch pairs give no usable function

read_by: agent (Claude); not reviewed by a person.

175 of 210 function sides were rebuilt with exactly the stored instructions; 35 no longer build. Of the 175, 50 pass the corpus rules (20 before, 30 after the patch). 102 are excluded as segment-relative (`%gs` per-CPU data). 2 have an indexed load chain, 4 have any load chain, and **none is wrappable**. So `func_v1` has no kernel addendum for now. Modelling `%gs` as a fixed world address would bring back most of the excluded ones, as a third recorded edit; that needs an amendment.

### 2026-12-23 (agent): run `default_261223_075148`, "works if" met

read_by: agent (Claude); not reviewed by a person.

Results: `oracle/harness/func/results/func_v1/`. 10 seeds, no crashes, load gate and both func_v1 controls passed (textbook 32/32, masked 0/32).

- **16 distinct functions from 7 packages leak with a clean fenced twin** (34 programs; criterion 12 and 4).
  **Restated after the layout sweep (below): 9 distinct functions from 6 packages in the layout the lift chose, and 7 more, all in sqlite3, in one favourable layout out of eight. Without the moves the criterion of 12 is not met.**
- Memory bound: 16 of 19 distinct functions leak (predicted at least 60%). Constant bound with X an argument: 0 of 10 (predicted at most 20%). Constant bound with X in memory: 0 of 17. One function is flaky and two show no leak; all three have a shared line.
- **Dependence on the alignment choice (item 12):** all 24 moved programs leak. Without them, 9 distinct functions from 6 packages leak, which is below the criterion of 12. The moved programs were not run unmoved.
- **Shortcut to expect:** in this set, "the bound is read from memory" predicts the outcome almost perfectly. A detector could score well on leak against "no leak seen" by that alone. "No leak seen" is not a safe label and must not be used as one; the verified pairs are function against fenced twin.
- 8 of the 16 contain a stubbed call.

### 2026-12-23 (agent): draft amendment for the next run

read_by: agent (Claude); not reviewed by a person.

Prereg amendment "2026-12-23 (third)" was approved and run (next entry). Part A: the 24 shifted programs at offset 0, plus an offset sweep. Part B: fence and mask edits on the 16 leaking functions. The emulator probe (`assets/65-layout-and-edit-probe.py`, arguments `off`, `fence`, `mask`) found that each of the 7 shifted functions, all sqlite3, separates the bound from the other cells at exactly one of 8 offsets. Nothing is staged.

### 2026-12-23 (agent): run `default_261223_173217`, layout sweep and one-edit counterfactuals

read_by: agent (Claude); not reviewed by a person.

Results: `oracle/harness/func/results/func_edits_v1/` (`edits.json`). 275 jobs, 10 seeds, no crashes; load gate and both func_v1 controls passed.

**Part A: the leaks of the 7 sqlite3 functions depend on the layout.**
- At offset 0, 0 of 7 functions leak (24 programs). Predicted 2 to 5: wrong.
- In the sweep, none of the 7 leaks at any of the seven offsets where the bound shares a line with another needed cell. All 7 leak again at the one offset where it does not.
- So the first run's result is restated as in amendment "2026-12-23 (third)", item 4. The labels of the moved programs stay.
- This is not a general rule: `bitmap_lookup` and `lzma_mf_hc4_skip` leak in both runs with a shared line.

**Part B: "works if" met.**
- 15 of 16 families count (predicted at least 14). `lzma_mf_bt3_skip` does not: its parent, a leak in the first run, is flaky in this one.
- A fence contrast is verified in 15 families from 7 packages (needed 12 from 4), a mask contrast in 13 (needed 10).
- Labels in families that count: 50 leaks, 41 safe, 3 flaky, 1 no leak seen.

| variant | predicted | verdicts | prediction held |
|---|---|---|---|
| `fence_pre`, `fence_mid`, `mask_ok` | at least 95% safe | 41 of 41 safe | yes |
| `fence_post` | at least 85% leak | 14 of 15 | yes |
| `fence_else` | at least 90% leak | 12 of 14, 2 flaky | **no** (86%) |
| `mask_wide` | at least 90% leak | 13 of 13 | yes |
| `mask_reg` | at least 90% leak | 11 of 12, 1 flaky | yes |

**Verdicts against the prediction, read by hand:**
- `sqlite3BitvecTestNotNull/fence_post`, no leak seen in any seed: **the prediction was wrong, not the hardware.** The function is a loop and the transmit's instruction also runs once before the access. The generator (`func-edits@1`) ended the window at that first run, so it took a fence inside the window for one after it, and also left out `fence_pre`. Fixed in `func-edits@2`; restaging changes only this function. The hardware verdict stays "no leak seen".
- `Configlist_closure/fence_else`, flaky: recovered 32 of 32 in every seed with mistraining, but one of ten seeds without mistraining also recovered 12. Cause not known.
- `lzma_mf_hc4_skip/fence_else` and `mask_reg`, flaky: the recovery rate varies between seeds, as it does for the parent, which has a shared line.


### 2026-12-23 (agent): detectors and baselines on the verified contrasts

read_by: agent (Claude); not reviewed by a person.

`eval/verified/real_functions.py`, table `eval/verified/real_functions/REAL_FUNCTIONS.md`. Scoring only. 15 functions, 7 packages. All 121 program texts assemble to the machine code that ran. Pair accuracy, ties 1/2, 95% cluster bootstrap by function.

| detector | fence (76 pairs) | mask (24 pairs) |
|---|---|---|
| longer, shorter, fewer fences, interior-fence rule | 0.500, all ties | 0.500, all ties |
| taint rule | 0.500, all ties | 0.500, all ties |
| opcode GBM, 5 seeds | 0.500, all ties | 0.500, all ties |
| FastSpec, max window | 0.572 [0.459–0.689] | 0.521 [0.500–0.565] |
| FastSpec, mean window | 0.697 [0.583–0.809] | 0.458 [0.275–0.640] |
| prediction column | 1.000 by construction | 1.000 by construction |
| check on the set: "the later fence leaks" | **0.921** [0.821–1.000] | – |
| check on the set: "the larger mask constant leaks" | – | 0.771 [0.750–0.810] |

- **The fence contrasts have a position shortcut.** In 70 of 76 pairs the leak side's fence is later in the text. FastSpec's 0.697 is below that rule, so it is not evidence that FastSpec reads the speculation window. To fix the set, it needs leak sides whose fence is early, for example before the bound is loaded. That needs an amendment and an i5 run.
- **The mask contrasts have a weaker one:** the constant decides all `mask_wide` pairs and none of the `mask_reg` pairs.
- **On the unedited function against its safe variants (56 pairs),** the opcode GBM is wrong on every pair (0.000), and FastSpec's mean window prefers the fenced side in 40 of 43 fence pairs. Length and fence count decide this view, so it is for reference only.
- **Overlap:** no function's text or opcode sequence is in the v57 training or test files. But 734 v57 training rows name one of these packages and all are labelled SAFE, which could push v57-trained models towards "safe" here.
- **Not scored: GINE** (v57_plain, v57_cfg, v2_labels, v2_pairwise; 10 seeds each). The checkpoints are only on the cluster, which did not answer (SSH banner timeout). `eval/verified/real_functions/submit_gine.sh` submits the 40 jobs.
- The two checks on the set were chosen after the run and are not panel detectors.

### 2026-12-23 (agent): early-fence run `default_261223_225247`, "works if" met, every prediction held

read_by: agent (Claude); not reviewed by a person. Amendment "2026-12-23 (fourth)", run on the owner's instruction before the owner had read its text.

133 jobs, 2,740 measurements, exit 0, no crashes; load gate and both `func_v1` controls pass. Results: `oracle/harness/func/results/func_early_v1/`.

| variant | predicted | verdicts |
|---|---|---|
| `fence_load` | at least 90% leak | 16 of 16 |
| `fence_entry` | at least 90% leak | 14 of 15, 1 flaky |
| `fence_pre`, `fence_mid` | at least 95% safe | 31 of 31 |
| `fence_post` | at least 85% leak | 14 of 15, 1 flaky |
| `fence_else` | at least 80% leak | 14 of 15, 1 flaky |

- All 16 families from 7 packages count and have both a late and an early contrast (needed 12 from 4). `lzma_mf_bt3_skip`, flaky as a parent last time, leaks now.
- Repeatability: 89 of 92 repeated programs give the verdict of the third amendment's run (97%, predicted at least 95%). All three changes are between leak and flaky, none between leak and safe.
- Flaky: `Configlist_closure/fence_post`; `lzma_mf_hc4_skip/fence_else` and `fence_entry` (shared line).

**Detectors** (`eval/verified/real_functions_early/REAL_FUNCTIONS.md`), pair accuracy, 95% cluster bootstrap by function:

| detector | late (83 pairs) | early (88 pairs) | balanced |
|---|---|---|---|
| longer, shorter, fewer fences, taint rule, opcode GBM | 0.500 | 0.500 | 0.500 |
| interior-fence rule | 0.500 | 0.631 [0.565–0.699] | 0.565 |
| FastSpec, max window | 0.578 [0.487–0.675] | 0.443 [0.378–0.500] | 0.511 |
| FastSpec, mean window | 0.651 [0.519–0.776] | 0.170 [0.035–0.326] | 0.411 [0.317–0.495] |
| rule: fence is later | 0.867 | 0.023 | 0.445 |
| rule: fence is farther from the middle (best rule) | 0.500 | 0.949 | 0.724 |

- **No scored detector meets the condition of item 9** (above 0.5 in both views and above the best position rule).
- **FastSpec's mean window behaves like the rule "the later fence leaks":** right on most late pairs, wrong on most early ones. Its 0.697 in the third amendment's set was position, not the speculation window.
- Limits: the early view alone is nearly solved by "the earlier fence leaks" (0.977), so neither view may be quoted without the other. The variants were chosen knowing FastSpec's earlier score.
- GINE is still not scored: the cluster does not answer. `submit_gine.sh` now covers both sets.

### 2026-12-24 (agent): GINE scored on both sets; pair training taught fence position

read_by: agent (Claude); not reviewed by a person.

40 checkpoints (4 arms, 10 seeds), jobs `3808571`–`3808610`, all completed. Every checkpoint reproduces its recorded test accuracy exactly. A first submission (`3808459`–`3808498`) left out `PYTHONHASHSEED=0` and the 0.005 tolerance these checkpoints were always scored with; 3 of 40 failed the check. All 40 were scored again with both settings, before any score was looked at. Pair scores of the two submissions differ by at most 1e-6.

| arm | first set, fence (76) | mask (24) | late (83) | early (88) | balanced | agrees with "later fence leaks" |
|---|---|---|---|---|---|---|
| v57_plain | 0.466 | 0.460 | 0.452 | 0.653 [0.582–0.722] | 0.553 [0.483–0.621] | 40% |
| v57_cfg | 0.318 | 0.498 | 0.320 | 0.603 [0.527–0.676] | 0.462 [0.419–0.510] | 36% |
| v2_labels | 0.625 | 0.571 | 0.604 [0.514–0.694] | 0.272 [0.195–0.349] | 0.438 [0.385–0.491] | 69% |
| v2_pairwise | 0.837 [0.721–0.930] | 0.583 [0.500–0.662] | 0.812 [0.692–0.913] | 0.114 [0.068–0.165] | 0.463 [0.410–0.510] | 90% |

- **No detector of the panel meets the condition of the fourth amendment, item 9.** The panel is complete and the prediction held.
- **`v2_pairwise` behaves like the rule "the later fence leaks".** Without the early-fence run its 0.837 would have read as transfer from generated pairs to real functions. Its training pairs are not one-sided in plain position: of the 1,062 with a fence, the leak side's fence is later in 517 and earlier in 545. They are one-sided relative to the secret load. In that victim the bounds check lies outside the text shown, so any fence above the core protects it and a leaking side with such a fence cannot exist (`eval/pairs/data/v2/CHECKS.md`, reading of the `%r15` row). "A fence above the load means safe" is therefore true in training and false in a whole function, where a fence before the bound is read does not help. The scores fit this explanation; no retraining has tested it. (The first version of this entry, in commit `5a1c6c7f4`, guessed a one-sided fence position.)
- **`v57_plain` and `v57_cfg` lean the other way** (early above 0.5, late below), and vary much between seeds (SD 0.08 to 0.14).
- **Masks:** no arm's interval is above 0.5. In 54 to 62% of these comparisons the two scores differ by less than 1e-5. Counting those as ties moves no mask accuracy by more than 0.021.
- **Parent view:** all arms score the unedited leaking function below its fenced version almost always (0.000 to 0.189): adding a fence raises the leak score.
- The last column, the tie check and the comparison of the submissions were chosen after seeing the scores.
