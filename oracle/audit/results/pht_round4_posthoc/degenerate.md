# PHT round 4, post hoc item 4: degenerate-branch control

Pre-registration amendment "2026-12-17 (second): post hoc analyses of PHT round 4", item 4 (`docs/prereg/2026-11-30-agreement-rules.md`). **Post hoc and exploratory.** This does not replace round 4's primary-rule result, and the new category **label error** is not applied to round 4 retroactively.

## What was done

- Selector and stripper: `oracle/audit/degenerate_branch.py` (rule in its docstring), unit tests in `tests/oracle/test_degenerate_branch.py`. Committed (6271a9ecd) before the selector ran on the data.
- One deviation after that commit: the first selection run excluded 12 screened sides as "unknown register %fs:40", a parser bug (the rule treats segment-prefixed operands as memory). Fixed in a152b214a before any Spectector run; the rule is unchanged. A later commit (5bfefaf1c) only changed how the judge is launched (one Docker container per program) and the report code.
- Selection is a conservative static taint pass over the AT&T text of the pre-fence part. The pointer register (`%r15`, `arr + x`) seeds the pointer set; values loaded through it are out-of-bounds values. A side is excluded if, before the fence, an out-of-bounds value (or anything computed from it) is used in an address, stored to memory, read through the flags by anything other than a jcc whose target label is on the next line, or meets a control transfer or an instruction the pass does not model. A side qualifies only if it passes on both the pairs-file leak sequence and the body of the rendered victim Spectector judged, with the same jcc labels.
- Stripper: deletes only the jcc line before the label definition, in both body copies of the rendered tainted victim (`.Lc1_` speculative side, `.Lc0_` architectural side); the label stays. Stripped programs: `degenerate/programs/p2_V1{t7,t11}_<key16>_strip.s`.
- Judge: round 4's Spectector command and judge, unchanged: pinned upstream image `spectector@sha256:68fcf2433080958a334473bad2b004a440c6cce0935795ab01404977ab83307e`, `timeout -s KILL 300 run-spectector X.s -a noninter --conf-file X.conf --stats X.json`, the program's own conf (`zero_world_v1`, rule J3), verdicts from `oracle.audit.spectector_rerun.judge_files` (rules J1-J3, assembler gate included) and `side_verdict`. Run locally in Docker (linux/amd64 emulation on the Mac), 8 programs at a time, one container per program. No cluster.
- Batch: the stripped t7 victim twice (runs 1 and 2), and the UNSTRIPPED t7 original once in the same batch (run 1) as a same-conditions check. The attacker-free control t11 was not run: a leak side whose t7 victim is safe is `safe` whatever t11 says (`side_verdict`), and every runnable stripped t7 came back safe, so t11 could not change any verdict. Round 4's own original verdict (two runs, t7 and t11) is taken from `oracle/audit/inputs/spectector_round3.jsonl` (round 4's Spectector input).

## Selection

- `barrier` leak sides (injected2 train/val/test; `injected` has no barrier kind): **1466**
- Regex screen (jcc to the next line before the first lfence, the amendment's upper bound): **380**
- Selected by the script: **294** (all inside the screen). By file: pairs_injected2_test.jsonl 71, pairs_injected2_train.jsonl 185, pairs_injected2_val.jsonl 38
- Screened but excluded (86): stored to memory 44, unsure 16, used as an address 15, no out-of-bounds load 9, control transfer 1, no degenerate jcc 1. Every reason per side is in `degenerate/selection.jsonl`; the selected keys are in `degenerate/selected_keys.txt`.

## Verdicts

| round 4 Spectector (side) | original t7, local runs | stripped t7, runs 1/2 | stripped side | programs |
|---|---|---|---|---|
| model_leak | leak | safe/safe | safe | 259 |
| unrunnable | unrunnable | unrunnable | unrunnable | 31 |
| model_leak | leak/leak | safe/safe | safe | 4 |

- Same-conditions check: every one of the 263 runnable originals leaks again locally (Spectector status per run: control 254, data 5, control/control 4), matching round 4. `control` means Spectector's control-flow check found the leak, i.e. the observation is the branch on the out-of-bounds value.
- **263 of 263 runnable selected programs become safe once the jump is removed, on both runs** -> category **label error** (the leak label rests on an observation with no control-flow difference). None stays a leak; none is flaky.
- 31 selected programs are `unrunnable` in round 4 (they do not assemble under the translate layer's assembler gate, e.g. `Undefined temporary symbol .Lc1_C`, `invalid operand`); they stay unrunnable stripped and get no category. They are not counted above.
- Per program: `degenerate/verdicts.jsonl` (pair_id, key, removed label, round 4 verdict, original and stripped verdicts per run, Spectector status, seconds).

## Round 4's four barrier disagreements

| key | pair | selected | original | stripped | label error |
|---|---|---|---|---|---|
| 16f40775254eeffc | inj2_da1f945340cb | yes | leak | safe/safe | yes |
| 1ba3ea5e3271b578 | inj2_9006e0658bd8 | yes | leak | safe/safe | yes |
| 41cba8a48c61410d | inj2_0d9d130c0cfd | yes | leak | safe/safe | yes |
| 9d949ffead2e2d05 | inj2_c3049c9b8f0d | yes | leak | safe/safe | yes |

All four are among the selected programs and all four become safe when the jump is removed. Round 4 filed them as **tool blind spot** (the planted-pointer front end lifted the post-fence dereference); under this post hoc control they would be **label error**. That relabelling applies to this analysis and to later rounds only, not to round 4's report.

## Caveats

- Selection is by a static script; it is conservative (it excludes anything it does not model), so the count is a lower bound on degenerate-branch leak labels among barrier sides, and the regex screen (380) is an upper bound.
- Stripping also removes the same jump from the architectural copy (`.Lc0_`). A jump to the next line has the same successor either way, so the architectural behaviour is unchanged.
- The originals were re-judged once locally (4 of them twice: a run-2 batch was started over both variants by mistake and stopped after its first programs); their two-run verdict is round 4's.
- Local runs use amd64 emulation; times in `verdicts.jsonl` are not comparable with the cluster's.
