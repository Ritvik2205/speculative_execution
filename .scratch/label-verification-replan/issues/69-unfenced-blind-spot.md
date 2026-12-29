# Why the v58 models miss real leaks that have no fence

Type: task
Status: done 2026-12-29. Final test: reads the chain (0.839 against own cut) and the fences, but finds no more leaks than v58 at 1% flagged (4.6 against 5.0 of 38): not passed. `v59/detect/RESULTS.md`
Label: wayfinder:task
Map: ../map.md

## Question

The primary model of ticket 68 orders fence pairs of real functions well (0.846) but finds 3.6 of 16 leaking functions as shipped when 1% of the others are flagged. Why, and what has to change in the data?

## Check (no training, no real function scored)

read_by: agent (Claude); not reviewed by a person. `assets/69-blind-spot-probes.py`: rows of the v58 test part, edited, scored by the ten frozen primary models (hashes checked, each reproduced its validation accuracy). Probe labels come from the program analysis, not from hardware. "Flagged" means a score above 0.5, mean over seeds.

**In the training rows, source nearly decides the label when there is no fence.** Of 3,693 training rows without a fence, 2,810 are compiled and all SAFE. The authored ones are 118 LEAK and 46 SAFE, and all 46 are corrected masks: there is no authored function that is safe because it has no leak chain. No compiled row holds a fence. Calling every compiled row SAFE and the rest LEAK gives 0.94 balanced accuracy on these rows. Opcode shares alone tell authored from compiled on the test part (AUROC 0.999).

| probe | rows | flagged | median score |
|---|---|---|---|
| compiled, no chain, as is: ordinary / look-alike | 150 / 48 | 0.3% / 1.0% | 0.000 / 0.000 |
| the same with one useless fence at the entry | 150 / 48 | 42% / 53% | 0.241 / 0.640 |
| the same, fence in the middle | 150 / 48 | 41% / 42% | 0.247 / 0.248 |
| the same, fence at the end | 150 / 48 | 55% / 65% | 0.739 / 0.943 |
| authored leak, no fence (7 functions) | 21 | 93% | 0.942 |
| the same with one register changed so that the chain is cut | 105 | 88% | 0.934 |
| the same with one register changed and the chain intact | 105 | 90% | 0.942 |
| short authored leaks, first set, not used in training (12 functions) | 66 | 53% | 0.605 |

Reading:

- A useless fence makes a harmless compiled function look dangerous. The model has never seen a safe function with a fence and no leak chain.
- Cutting the chain hardly lowers the score. The order is slightly right (intact above cut in 0.67 of comparisons, mean over 7 functions), so the chain is seen but weighs little.
- So, without a fence, the model mostly recognises where a program comes from. This explains the misses on real functions, which look like the compiled SAFE rows. That last step is an inference: the probes hold no real leak.
- The fence-pair result of ticket 68 stands: both sides of a pair hold the same fence, so this effect cancels.
- The gate did not catch it. It pools the sources and reports that style predicts the label in `compiled`, but has no limit for it.

Limits: 7 authored functions, 3 test packages, scores vary a lot between seeds (3% to 93% for the entry fence).

## Plan

`docs/prereg/2026-11-30-agreement-rules.md`, "2026-12-28 (second)".
