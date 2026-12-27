# v58: training data for one question

Written 2026-12-24, before the first build. Thresholds in "Gate" were fixed before any count of the built set was seen. The raw sources had been surveyed (ticket 66 and the counts quoted here).

## Question the rows answer

Does this x86-64 victim code leak through a mispredicted conditional branch (PHT, Spectre V1)? LEAK or SAFE. No other class: none has verified victim-code data.

A row is a whole function or program as it ran, **with its label lines**, so every direct jump has a target in the text and the bounds check is visible.

## Sources and tiers

Every row has a `stratum`, a `tier` and a `cluster`.

| stratum | LEAK | SAFE | tier |
|---|---|---|---|
| `template` | pht_v1 programs whose verdict is leak: parents of the 144 distinct chains, and verified variants | their fenced twins, and verified safe variants | `hardware` |
| `revizor` | V1 programs with 10 of 10 violations | the same programs' variants with 0 of 10 | `hardware` |
| `authored` | hand-written C victims (`v58/victims`), gcc and clang, that leaked with a clean twin; their edits verified as leak | their fenced twins, and edits verified as safe | `hardware` |
| `compiled` | none | Debian functions, gcc and clang, in which the census finds no chain | `assumed` |

- **A prediction is never a label.** Counterfactual variants enter only with a verdict from the run of 2026-12-27, which covers all 144 chains on one boot. The earlier 30-family pilot is no longer read.
- **"No leak seen" is never a SAFE label** for a real function. A function with a census chain, or with an analysis cut short, in any of its builds is left out in all of them.
- SAFE in `revizor` means: not violated with the 200 inputs of its parent. That is weaker than safe for all inputs, and the row says so (`safe_scope`).
- `compiled` SAFE is an analysis result, not a verification: the census stops at calls and looks only at relational jumps. It is split in two kinds. `lookalike`: no calls, analysis complete, no census chain, and yet the linear text scan sees a loaded value feeding a later address behind a jump. `ordinary`: the rest.
- Excluded: attack programs (timer or flush), windows cut from functions, augmented copies, rows labelled by file name, model output without a verdict, ARM and RISC-V.

## Text form

Every row, whatever its source, is printed by the same assembler (`llvm-mc`, AT&T syntax), so mnemonic spelling does not name the source. Labels become `.L0, .L1, ...` and external symbols `sym0, sym1, ...`, in order of appearance. Comments and directives are dropped. Compiled functions keep the edits they were run with: a call goes to a local stub that returns 0, a jump out goes to a `ret`. The real-function tests use the same edits and must go through the same `normalise`.

## Held out

- The seven packages that hold the 16 leaking real functions (sqlite3, bash, xz-utils, procps, gawk, gzip, diffutils) give no training row, from either compiler.
- Revizor programs used by the frozen PHT test set `pht_r6` go to test, never to train.
- Test sets: (1) real-function pairs, late and early fence (`func_v1`, `func_early_v1`), unchanged; (2) the held-out part of `template` and `revizor`; (3) a realistic mix: the 16 leaking functions among functions of the seven packages without a chain.

## Splitting

Whole clusters only. Template: rows that share a leak chain. Revizor: rows of one base program. Compiled: a package, both compilers. In addition, near-duplicate opcode bags (Jaccard >= 0.8, `v57/neardup.py`) join clusters in `revizor` and `compiled`. Template programs share a fixed gate, so for them the bag is that of the body alone. About one fifth of the clusters go to test, with seed 20261224.

## Sampling

- At most 3 parent bodies per chain. The commonest chain alone holds 431 of 673 bodies.
- At most 200 `ordinary` functions per package and compiler, spread over optimisation levels. All look-alikes, at most 100 per package and compiler.
- Inside `template` and `revizor` LEAK and SAFE stay within 40:60 of each other. If a source is more uneven, rows are dropped by seed from the larger side, whole kinds first.
- **Template core.** The parent, the gate-fenced twin and the verified variants of each of the 144 counterfactual families are marked `core`. The twin is in since the second build (2026-12-27), because the families now also have fences in the gate that leak; this was decided before that build's gate was run. Other parents and twins of the same chains are not core. (First build: only the 30 pilot families, without the twin.) The gate is scored on the core and on all template rows. Only a part that passes may be trained on.
- **Revizor core** (added after the first gate run, which failed on fence position at 0.867: fences at the start or end always leak, fences in the middle never do). `core` holds the variants without fences, the fence variants made as counterexamples (`cf_*`), and the middle-fence twin of programs that also have a leaking wrong-path fence. So one program has the same number of fences on both sides.
- **Authored** (written 2026-12-27, before any result of the victims was scored). Cluster: one C function, all builds and edits. `core`: the programs that also have a step B family that counts, so a fence stands on both sides; the others have only a body and a twin. Items 4, 5 and 7 of the gate apply to it with the same limits, and its core joins item 6. Training rows near a held-out function or a real-function test row are dropped. If two runs disagree on a program, it has no label.
- **Authored, second set** (written 2026-12-27, before any program of it ran on hardware, after the third build failed). The first set was too small (median 15 instructions, no calls). From the fourth build on, the authored core is the second set only (`v58/victims2`: median about 65 instructions, all with calls), and without its lone `fence_entry` variant: a fence on the first instruction can never protect, so its place alone gives the label. The same fact is in the core with both labels, as `fence_entry_mid` (safe) and `fence_entry_post` (leak). First-set rows and lone entry fences stay in the files, outside the core. Which functions are held out is drawn anew, because the set of functions changed; nothing had been trained.
- Item 6 of the gate pools the cores and `compiled`, the rows that may be trained on.
- Strata are never pooled into one accuracy.

## Gate (must pass before any training)

Scored on the test part with rules fitted on train, balanced accuracy of LEAK against SAFE.

A numeric feature gets a depth-2 decision tree, so "in the middle" is covered as well as "above".

1. Every row assembles, and every direct jump has its target in the row.
2. No cluster, package or near-duplicate crosses the split (at most 1% of test rows with a twin in train). No row is in the locked v54 test, no training row in a test set of ours.
3. No two rows with the same normalised text carry different labels.
4. **Inside `template` and inside `revizor`, no single-feature rule scores above 0.65**: presence of any one opcode; presence of a fence; number of fences; length; number of labels, jumps, loads.
5. **Fence position alone** (relative position of the first and of the last fence) scores at most 0.65 in each.
6. Pooled over all strata, the same rules at most 0.75. The `compiled` stratum has only SAFE rows, so style predicts the label there by construction. This number is reported, and a detector's false-alarm rate on `compiled` is reported on its own, never averaged in.
7. LEAK rows contain a fence at least 0.5 times as often as SAFE rows in each hardware stratum.

A failed item is reported as failed. Thresholds do not move after the build.

## Known gaps, stated up front

- No verified SAFE look-alike from a real program (ticket 61). LEAK in compiled style in training comes only from the `authored` victims (since the third build, 2026-12-27): one author, median 15 instructions, no calls. The 16 real leaks are the test set.
- One CPU, one template, two generators.

## Files

`v58/build.py` (builder), `v58/gate.py` (gate), `v58/clang_asm.py` (clang assembly), `tests/v58/`. Rows go to `oracle/build/v58/` and are **not committed**: the compiled stratum is third-party code. `v58/REPORT.md` and `v58/manifest.json` (counts, sha256) are committed.
