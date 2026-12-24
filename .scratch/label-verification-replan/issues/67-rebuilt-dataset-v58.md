# Rebuilt training set, v58

Type: task
Status: first version built; the gate fails on the pooled set, so nothing may be trained on it yet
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

## Next, both need the i5

1. Staged, draft amendment 2026-12-24: 144 families with fences in the gate, 2,290 jobs. If verdicts follow the predictions, it raises the template core from 30 to at most 144 families and removes failure 2.
2. Leaks in compiled style for failure 1. Clang builds of the training packages hold 17 programs (14 functions: pcre2, expat, libuv1, bzip2, zlib) for which the emulator found a world where they would leak; the gcc builds hold 20 more in pcre2 and less, already tried without a leak. On the first run 16 of 46 functions leaked, and the gcc builds of 4 of these 14 were among those that did not, so expect a few at most. A larger source is needed, such as textbook V1 victims in C, compiled by both compilers at several levels and run whole.
