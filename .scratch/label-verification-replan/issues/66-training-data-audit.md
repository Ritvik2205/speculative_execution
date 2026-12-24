# Training-data audit

Type: task
Status: resolved (audit); the rebuild it recommends is not started
Label: wayfinder:task
Map: ../map.md

## Question

Owner, 2026-12-24: go through all training data and judge it as data, not through a model: representation of each class, correctness, sufficiency (benign included), sampling and distribution. Is something being overlooked?

read_by: agent (Claude); not reviewed by a person. Script: `assets/66-data-audit.py` (2 s). Other counts were computed in the session of this date from the same files.

## Scope

- **Live sets:** v57 leak/safe (train 4,068, test 1,033, x86 only) and v57 plus the injected pairs (`gine_train_labels.jsonl`, 7,646).
- **Older:** v54, v55, v55h (nine classes). Further training on them is already ruled out.

## Findings, worst first

1. **No row keeps its label lines, so no direct jump has a known target.** 0 of 5,101 v57 rows, and 0 of v54 and v55. 3,891 v57 rows contain a direct jump. The graph option for branch edges (`cfg_control_edges`) changes 0 of 4,068 training graphs, so the arms v57_plain and v57_cfg were trained on identical graphs. It changes all 65 leaking real-function programs tested on 2026-12-24. The source pools checked (Debian benign, Revizor label pool) have lost the labels too, so rows must be extracted again from the assembly.
2. **The SAFE class is one kind of code.** 2,537 rows: gcc on Debian (33 groups in all, 15 in train), 98% of them windows cut from functions, no verified row.
   - Fence, timer or cache flush: 0 rows. In the corpus LEAK rows: fence 53%, timer or flush 35%. "A fence means leak" is what this teaches.
   - `ret` in 22% of SAFE and 97% of corpus LEAK. Clang-style labels in 2% and 39%.
   - A rule that asks only for a fence, timer, flush, Revizor's `%r14` addressing or a clang label flags 78.4% of LEAK and 8.2% of SAFE: balanced accuracy 85.1% without looking at a leak.
   - A value read from memory feeds a later address behind a conditional jump in 14%; with an indexed first read, in 1.6% (40 rows).
3. **Most LEAK rows do not show a leak.** Labels come from the file name. Estimated share of corpus rows with the class's own ingredient and a dependent access: SPECTRE_V1 81%, MDS 59%, L1TF 46%, RSB 31%, BHI 18%, V4 6%, RETBLEED 5%, V2 4%, INCEPTION 0%. The scan misses some (some V1 misses are real chains), but hand-read RETBLEED and INCEPTION rows are empty functions with `ret`, NOPs and indirect jumps.
4. **Attack programs, not victims.** 705 LEAK rows contain a timer or flush: 100% of corpus L1TF, 87% MDS, 75% V4, 55% RETBLEED. This contradicts the scope of 2026-12-23 (victim code).
5. **Five of the nine classes are not properties of the code shown.** RETBLEED, INCEPTION, RSB, BHI and V2 depend on the CPU and on predictor training elsewhere. The text only shows a `ret` or an indirect jump, which SAFE code has as well (22% and 6%). None has a verifier here.
6. **Broken rows.** 39 rows marked x86 contain ARM instructions, 30 of them SPECTRE_V2 (19% of its rows). 275 of 2,012 corpus LEAK rows (14%) fail at least one check: they do not assemble as stored, contain ARM instructions, have a jump before its compare, or a `pop` after `ret`. SAFE: 73 of 2,537 (3%). Some assembly failures are only a stray function name. In V1 rows with renamed registers the chain is visible in 45%, against 81% unaugmented; in a hand-read one the index register is lost.
7. **Hardware rows are all LEAK.** All 552 Revizor rows, so `%r14` sandbox code means LEAK. **982 safe variants of 217 of these programs, each 0 of 3 violations on the i5, exist in `eval/data/revizor_hwlabel_trainpool.jsonl` and are not in v57** (the build script says they were to be added). Known error of such labels: 5 of 121.
8. **Less variety than the row counts suggest.** Train LEAK 2,039 rows behave like about 100 equal-sized clusters; SAFE like 14 packages. Independent sources in v57: V4 14, RSB 12, V2 39, L1TF 52, MDS 65. V1 is the only broad one (347), 300 rows of it FastSpec's generated variants.
9. **The injected pairs** (3,578 rows, 103 groups, labels made by Spectector) have no such shortcut: opcodes are balanced. But 70% have no conditional jump in the text, so the bounds check is not visible and the label depends on something the row does not show.
10. **The 50:50 test hides the real task.** In 10,786 distinct shipped functions, 188 (1.7%) contain a leak chain and 16 leaked of 46 tested. At a 5% false-alarm rate a perfect detector of those 16 would raise about 540 false alarms (precision about 3%); at 1%, about 13%. The 16 is a lower bound for that population.
11. **Contamination.** 286 rows of the locked v54 test are in both live training sets.

What is fine: length is matched, no near-duplicate crosses the v57 split, contradictory labels are rare (at most 10 rows by opcode sequence).

## Is there enough?

| | have | verdict |
|---|---|---|
| Conditional-branch leaks, verified | 144 distinct template chains; 16 real functions (kept as test set) | start for training; origins still too few |
| Other classes, verified victim code | none | cannot be trained as classes |
| Benign, ordinary | 2,537, one compiler, one distribution | rows enough, variety not |
| Benign that looks like a leak, verified | fenced twins and masked variants; no benign body from a real program (ticket 61 open) | **the main gap** |

## Recommended rebuild (data only)

1. Extract again with labels and whole functions; drop windows without the branch, the access and the transmit.
2. One task: conditional-branch leak in victim code, or not. Move the other classes out of the training label.
3. LEAK: the 144 chains with the bounds check in the text, capped per chain. Corpus rows only if they pass the ingredient check, marked as assumed.
4. SAFE in fixed shares: ordinary functions from gcc **and** clang; functions with a chain-like shape; code with fences and timers for other reasons; verified fenced and masked counterparts; a capped share of the 982 Revizor rows.
5. No augmented rows unless they assemble and keep the chain.
6. A gate before training: no single non-security feature or rule above a fixed balanced accuracy.
7. Report on a realistic mix as well as on pairs.
