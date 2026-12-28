# Rebuilt training set, v58

Type: task
Status: fourth build done; the cores and the pooled set pass the gate, rows outside the cores do not; no training approved yet
Label: wayfinder:task
Map: ../map.md

## Question

Ticket 66 found that the live training rows have lost their branch targets, that SAFE is one kind of code, and that most non-V1 rows show no leak. Owner, 2026-12-24: write the spec and build the first version from data we already have, with no training and no i5 run.

## Spec

`v58/SPEC.md` was written before the builder ran. Results go below it here and in `v58/REPORT.md`.

## Result, 2026-12-24

read_by: agent (Claude); not reviewed by a person. Full tables: `v58/REPORT.md`. No training and no i5 run took place.

| | train | test |
|---|---|---|
| hardware-labelled core, template (30 families) | 119 LEAK, 120 SAFE | 30, 30 |
| hardware-labelled core, Revizor | 62 LEAK, 66 SAFE | 23, 30 |
| compiled functions, assumed SAFE | 2,810 (12 packages; 1,503 gcc, 1,307 clang) | 821 (3 packages) |
| realistic mix from the seven held-out packages | | 16 LEAK, 5,942 assumed SAFE |

Outside the core there are more hardware-labelled rows (template 509 train rows in all, Revizor 407), kept in the files but not cleared for training.

**Fixed against ticket 66**
- Every direct jump has its target in the row; every row assembles. Template rows match the staged programs (all pilot rows compared); Revizor rows have the bytes of the archived programs (every 12th compared).
- Every LEAK row has a hardware verdict. No attack programs, no file-name labels, no ARM text.
- SAFE has two compilers, and Revizor's safe side is in.
- No package, program, chain or near-duplicate crosses the split.
- In both cores no single feature scores above 0.65 (worst 0.600 and 0.617).

**Gate failures**
1. **Pooled: 0.906 from one opcode (`pushq`).** All leaks are generated programs and all compiled functions are SAFE. A model can answer "looks compiled, so safe", and would then miss the 16 real leaks. More SAFE rows cannot repair this. Leaks in compiled code are needed.
2. **All template rows: 0.819 from "has a fence".** In the 114 chains without a counterfactual run a fence always means SAFE.
3. **All Revizor rows: 0.867 from the position of the first fence.** Fences at either end leak, fences in the middle do not. The core avoids this by using matched variants only.

**What the gate caught while building:** 533 rows broken by a printing error (`lock` prefix), and six template rows with a near-duplicate across the split. Reading the code, not the gate, found that a function could be SAFE in one build while another build of it had a chain.

**Changed after the first gate run:** the Revizor core was defined after seeing the 0.867, and item 6 was changed from all rows to the trainable rows. Thresholds did not move. The core test parts are small (60 and 53 rows).

**Weakest labels:** compiled SAFE. They rest on the census, which stops at calls and reads only relational jumps.

## Second build, 2026-12-27: all 144 template families

read_by: agent (Claude); not reviewed by a person. The fence run worked: 144 of 144 families count and every prediction holds (prereg 2026-12-24, item 9).

| | first build | second build |
|---|---|---|
| template core, rows (train + test) | 239 + 60 | 1,537 + 401 |
| template core, worst single feature | 0.600 | 0.630 (first fence position; limit 0.65) |
| all template rows, "has a fence" | 0.819 | 0.538 |
| all template rows, worst single feature | 0.819, fail | 0.660 (first fence position), **fail** |
| pooled, worst single feature | 0.906 (`pushq`), fail | 0.875 (`xorq`), **fail** |

- Failure 2 is gone. What remains in "all template rows" are the extra parents and twins outside the core (86 rows), which have no fence on the leak side. They stay out of training.
- The Revizor part is unchanged: core passes, all rows fail at 0.867.
- The pooled set still fails, and nothing may be trained on it. It needs leaks in compiled code.
- More rows are not more origins: still one template and 144 chains.

## Third build, 2026-12-27: compiled victims and their edits

read_by: agent (Claude); not reviewed by a person. Hardware part: both runs met their written criteria (prereg 2026-12-24 second, items 11 and 13). 27 of 40 functions leak, and all 80 staged edit families count.

New stratum `authored`: 716 train rows (425 LEAK, 291 SAFE, 22 functions) and 156 test rows (91, 65, 5 functions). Core: 574 and 128.

| gate item | second build | third build | limit |
|---|---|---|---|
| template core, worst | 0.630 | 0.630, pass | 0.65 |
| Revizor core, worst | 0.617 | 0.617, pass | 0.65 |
| authored core, fence position | - | 0.798, **fail** | 0.65 |
| authored core, other features | - | 0.600, pass | 0.65 |
| all authored rows, fence position | - | 0.815, **fail** | 0.65 |
| all authored rows, fence present | - | 0.666, **fail** | 0.65 |
| pooled, worst | 0.875 (`xorq`) | 0.805 (`pushq`), **fail** | 0.75 |

The two older failures outside the cores (all template rows 0.660, all Revizor rows 0.867) are unchanged. The authored core has 62% LEAK in train, just outside the 40:60 that the SPEC sets for `template` and `revizor`; the scores are balanced accuracy, so this does not drive the failures. Nothing was dropped.

**Why it fails** (training rows only, 5 folds over whole clusters; `assets/67-gate-diagnosis.py`). Looked at after the gate result, so exploratory.
- The victims are too small. Median length 15 instructions, against 45 for compiled SAFE functions. None contains a call; 74% of the compiled SAFE rows do. `pushq` is in 25% of authored leaks and 82% of compiled SAFE rows. Within compiled style alone, "contains a call" gives 0.843.
- In such short functions the relative position of a fence nearly gives its place relative to the branch and the access. Fences near the start or the end leak, those in the middle do not.
- Adding variants with two fences would not be enough. Simulated with the labels we expect, not measured (`assets/67-fence-pair-simulation.py`): fence position falls from 0.759 to 0.728, and to 0.691 if all single fences are left out.

## Fourth build, 2026-12-28: victims of ordinary size

read_by: agent (Claude); not reviewed by a person. Hardware: 35 of 35 functions and 271 of 271 programs leak, and all 101 edit families behave as predicted (prereg 2026-12-27, items 11 and 13).

| gate item, worst single feature | third build | fourth build | limit |
|---|---|---|---|
| template core | 0.630 | 0.630, pass | 0.65 |
| Revizor core | 0.617 | 0.617, pass | 0.65 |
| authored core | 0.798, fail | 0.639, pass | 0.65 |
| pooled (cores and compiled) | 0.805, fail | 0.702, pass | 0.75 |
| all template / Revizor / authored rows | 0.660 / 0.867 / 0.815, fail | 0.660 / 0.867 / 0.745, **fail** | 0.65 |

`v58.gate` still exits with 1 because of the last line. By the SPEC only a part that passes may be trained on: rows with `core`, plus `compiled`. That is 5,317 train and 1,499 test rows.

**What the pass does not show**
- The authored core was redefined (second set only, without the lone entry fence) and the second set was changed twice, all before its hardware run but with the gate's features in view. Shortcuts the gate does not test, such as combinations of features, may remain.
- The margin on fence position is 0.011.
- The authored leaks have one author. No call stands between entry and use on a leaking path.
- `compiled` SAFE is still an analysis result, not a verified label.
- The 16 real leaking functions are the independent test. No detector has been run on this build.

## Next

Training: ticket 68, plan drafted and not approved. The plan covers: the detectors, a bag-of-opcodes and a fence-position baseline on the same rows, several seeds, results per stratum, and the real-function pairs as the main test.
