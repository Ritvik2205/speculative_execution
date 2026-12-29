# Pre-registration: agreement rules for the cross-tool label audit

Date: 2026-11-30. Written before any audit result exists. No verifier output has been joined to the labelled pairs at the time of this commit.

Words used here (verifier, verdict, model leak, abstain, safe, broken sample, flaky verdict, independent verifiers, co-adjudicated sample, single-verifier label) are defined in `GLOSSARY.md`. Who votes on which class is fixed in `.scratch/label-verification-replan/issues/04-verdict-mapping.md`.

## 1. What is locked and what may be amended

Locked today:

- the structure of the primary rule (section 2);
- the list of comparison rules (section 4);
- the rejection thresholds (section 5);
- the report format (section 6).

May be amended, only before any audit number exists, each as a dated entry in section 8 with a reason:

- which verifiers vote on a class;
- the number of repeated runs N (section 2, step 2).

The original text is never edited. The audit report quotes the hash of this file's commit. The code that implements these rules is committed before the first verifier output is joined to the pairs.

## 2. Primary rule

One rule produces the verified labels. It is tiered by class and one verifier's verdict cannot be outvoted by others. For each sample, apply the steps in order and stop at the first that matches.

1. **Broken.** The speculation-off run leaks. The sample is excluded.
2. **Flaky.** Any voting verifier gives a flaky verdict. The sample gets no label and goes in the flaky bucket.
   - Revizor and the harness run N = 5 times with fresh seeds. Any split, even 4 of 5, is flaky.
   - Static and symbolic verifiers run once, plus one re-run to confirm they are deterministic.
3. **Verified leak (tier A).** The harness returns leak. This is enough alone, even if another verifier returns safe. That verifier's miss is logged in the blind-spot matrix.
4. **Verified model leak (tier B).** At least two independent voting verifiers return model leak, and none returns safe.
5. **Verified safe.** At least two independent voting verifiers voted, and every voter that did not abstain returns safe.
6. **Single-verifier label (tier C).** Exactly one voter returned model leak or safe, and the rest abstained or could not run. The label is kept and marked. It is never called verified.
7. **Disagreement.** One voter returns leak or model leak and another returns safe. The sample gets no label and goes in the disagreement bucket.

Further fixed points:

- **Harness non-recovery.** If the harness does not recover the secret, its verdict is abstain. It is safe only when the harness's positive control for the same class succeeded in the same boot.
- **Revizor and the harness count as two independent verifiers.** They differ in code base and leak model. Labels that rest on only these two carry a "single platform" flag, because both run on the one i5.
- **No verifier.** RETBLEED, INCEPTION and BHI samples go in a "no verifier" bucket. This is separate from "all abstain", where a verifier exists but could not judge the sample. They are kept in the data, never labelled, and excluded under every rule in this file.
- **Pairs.** A pair is a verified pair only when its leaking member is a verified leak or verified model leak and its twin is verified safe. There is no partial credit. Counts are reported per member and per pair side by side.

## 3. Disagreements

Disagreement samples stay in the released data as their own bucket, with every verdict attached. Under the primary rule they are excluded from detector training and testing.

Each one is read by hand and put in exactly one category. The reader does not see any detector's prediction.

- tool blind spot;
- translation error between verifier input formats;
- flake;
- genuine boundary case.

## 4. Comparison rules

These five are computed on the same verdicts and reported next to the primary rule. None of them produces verified labels. No rule is added after the audit starts.

| Rule | Keeps | Expected bias |
|---|---|---|
| Unanimous: every voter votes and all agree | Fewest samples | Towards easy textbook samples |
| Hardware decides: the Revizor or harness verdict is the label, static verdicts ignored | Most samples | Inherits the blind spots of one CPU, the boot-configuration dependence of V2, and "mechanism unconfirmed" |
| Leak needs hardware, safe needs symbolic | Middle | Safe set limited to code Spectector can finish: short, loop-free, no indirect calls |
| Majority of voters | Undefined with two voters | With three, two correlated tools outvote one |
| Any model leak: one model leak makes the label leak | Upper bound on leaks | Towards false positives |

## 5. When the primary rule is rejected

The primary rule is rejected if either holds:

- more than 5% of positive controls are not labelled leak or model leak, or any negative control is labelled leak;
- the verified set (tier A, tier B and verified safe together) is under 10% of the audited V1 samples.

If rejected, the fallback is "leak needs hardware, safe needs symbolic", and the paper says the fallback was used.

Separate from rejection: if the measured error correlation of a pair of "independent" verifiers on the controls is high enough that they count as one, the affected class drops from tier B to tier C. The class is demoted. The rule stands.

## 6. Report format

- **Verdict matrix.** One row per sample, one column per verifier, each cell one of the seven verdicts. Released as JSONL.
- **Bucket counts** per class and pair type: verified leak, verified model leak, verified safe, single-verifier, disagreement, flaky, broken, unrunnable, all abstain, no verifier.
- **Pairwise agreement**, on co-adjudicated samples only: raw agreement, Cohen's kappa and Gwet's AC1, each with a bootstrap 95% interval. Abstain and unrunnable are left out of these and reported separately as coverage.
- **2×2 confusion table** per verifier pair per class.
- **Transition table** from old label to new label, for the primary rule and each of the five comparison rules.
- **Disagreement category counts.**
- **Flaky split distribution** (1 of 5 up to 4 of 5), so a reader can apply a looser threshold.
- Krippendorff's alpha as one secondary line. No Fleiss kappa and no pooled headline figure, because coverage differs too much between verifiers.

## 7. Predictions

Written before the audit. Wrong predictions are reported.

| Quantity | Prediction |
|---|---|
| V1: Spectector and Revizor raw agreement on co-adjudicated samples | at least 85% |
| Spectector abstain share on `pairs_hw` | at least 30% |
| Current "V4" rows verified as true store bypass | 0 |
| Safe twins with an interior fence that come out verified safe | at least 90% |
| Flaky share | under 5% |

## 8. Amendments

### 2026-12-05: harness votes on Revizor-format V1 programs through the adapter; branchless "V4" rows leave the PHT row

Item amended: which verifiers vote on a class. No audit number exists yet: the cross-tool agreement audit has not run.

1. **V1 (PHT), Revizor-format programs.** The proof-of-concept harness votes through the Revizor-program adapter. That adapter plants a secret into the word the program reads on the wrong path, replays Revizor's recorded inputs and reads the cache set back.
   - **model leak**, flagged "mechanism named": the original recovers the planted secret. It is never **leak**, because a fuzzed program has no secret it is supposed to expose; the secret is ours.
   - **safe**: only for a variant (`fence_all`, twin) whose own original recovered in the same boot with the same plant table. The Kocher same-boot positive control does not make adapter non-recovery safe.
   - **abstain**: anything else, including "not wrappable" (no speculative secret, no observable transmit) and an original that does not recover.
   - The adapter and Revizor count as two independent verifiers. Labels resting on both carry the "single platform" and "Revizor inputs" flags.
2. **"V4" rows with no conditional branch** leave the V1 (PHT) row and become class "unknown mechanism". Revizor is their only voter, so they reach tier C at most. Neither the harness (not wrappable) nor Spectector's PHT analysis votes on them.

Reason: "Revizor-program adapter" map, `.scratch/revizor-harness-adapter/`. Recoveries were measured on 13 of 14 sampled V1 groups, with fenced variants at 0 of 1300 processes. All 7 "V4" groups seen have no conditional branch, so PHT cannot be their mechanism. The decision is recorded in that map's ticket "Leak-definition status of an adapter recovery".

### 2026-12-05 (second): the adapter does not vote; it failed the harness gate

Item amended: which verifiers vote on a class. This withdraws item 1 of the amendment above. No audit number exists yet.

1. **V1 (PHT), Revizor-format programs.** The Revizor-program adapter does not vote. Revizor remains the only verifier on these programs, so their labels reach tier C at most. Adapter verdicts may be reported as context, flagged "adapter, not a verifier", and never enter the primary rule.
2. **Item 2 of the amendment above stands.** Branchless "V4" rows are class "unknown mechanism", and Revizor is their only voter.
3. **The contract front end** of the proof-of-concept harness (symbol-contract samples: V1 and store bypass) is unchanged by this entry. It votes once it passes its gate, judged per front end.

Reason: the harness gate ("Proof-of-concept harness validation", `.scratch/label-verification-replan/issues/07-poc-harness-validation.md`) requires a verifier to pass every positive control it can wrap. On the i5 (runs `default_261205_035450`, `default_261205_190552` and `default_261205_205732`):
- the wrappable Revizor V1 original 174923 never recovered, in 0 of 3500 processes;
- 174716 and 175049 fire in 2–4 % of processes, so the five-seed rule reads them as flaky.

The positive controls were fixed before these runs and are not redefined after seeing the data.

### 2026-12-08: Spectector judge (rules J1–J3)

Item amended: how a Spectector run becomes a verdict (upstream and Spectector-Combined alike). No audit number exists yet: the cross-tool agreement audit has not run. Implemented in `oracle/translate/spectector_verdict.py` and `oracle/translate/spectector_run.py`, one test per rule in `tests/oracle/test_translate.py`.

1. **J1, weak fences.** A Spectector **safe** on a program that contains `sfence` or `mfence` becomes **abstain**. Both pinned images translate `lfence`, `mfence` and `sfence` to the same speculation barrier (`x86_table.pl`, lines 25–27). Only `lfence` counts as one here. A leak on such a program is unchanged.
2. **J2, leak witness from an unfinished run.** A run killed at the time limit (or ending with a non-zero exit) that printed a leak witness (`[Found data leak]` or `[Found control leak]`) gives **model leak**, with the reason recorded. It abstains instead if the class is outside the requested model, or if the run reported an unsupported instruction. An unfinished run with no witness stays **unrunnable**.
3. **J3, public-inputs policy.** A policy (`--conf-file`) is passed only where the sample's own source declares one, such as the Spectector paper's configurations for Kocher's examples. Its source is recorded with the sample. We never write or tune a policy. Every other sample runs with the default policy, which declares no public inputs. The audit reports the default policy's measured false-alarm rate next to every Spectector count: 2 of 150 Kocher examples and 1 of 45 conformance samples.

Reason: "Spectector judge amendments before the audit" (`.scratch/label-verification-replan/issues/41-spectector-judge-amendments.md`) and the blind-spot matrix (`oracle/blindspot/README.md`):
- J1: conformance F-3, where Spectector says safe on an `sfence`-only gadget whose secret the harness recovers.
- J2: L-1 and L-2, which printed a counterexample and were then killed at 3600 s. Spectector-Combined finishes L-1 as a leak.
- J3: W-1 and `kocher/intel/15/lfence.o2`, which are false alarms without the paper's policy.

None of the audit pair sets (`pairs_hw`, pool 2, `pairs_injected`, v2 injected, `pairs_linux`) contains `sfence` or `mfence` today, so J1 changes no audit row yet.

### 2026-12-08 (second): which controls count for rejection

Item amended: §5, the first rejection test. No audit number exists yet. The control registry is frozen at `oracle/controls/controls.json`, sha256 `39f9feecb9800099292e8427bdf4ff35188d700e81c91913a3b45dda4855555c`: 74 positive and 76 negative controls.

1. **Missed and uncovered.** A positive control is **missed** when the primary rule labels it verified safe or puts it in the disagreement bucket. It is **uncovered** when it ends single-verifier (tier C), all abstain, unrunnable, flaky or broken. The 5% threshold counts missed controls only. Uncovered controls are reported beside it, per class, as coverage; coverage is already tested by the second rejection test (verified set under 10%).
2. **Every negative counts.** The test "any negative control labelled leak" applies to all 76 negatives, whether their basis is measured, argued from the code (the 54 Kocher negatives) or a Revizor run with no violation next to a leaking twin. "Labelled leak" means verified leak or verified model leak.
3. **No removal by result.** A control leaves the count only for one of these reasons, none of which uses a verifier's output:
   - the file is not the one its source describes (for a Kocher example, it does not match the build the Spectector paper used);
   - its registry class or role contradicts its own source;
   - it cannot be built or run for a reason unrelated to any verdict, in which case it is uncovered, not removed.

   Each removal is listed in the report with its reason. A literature positive that every voter calls safe is a missed control.
4. **Per class.** The rejection test is evaluated on V1 (PHT), the only class with enough controls (62 positive, 61 negative). The 3 benign negatives of no class count in this test too. For every other class (store bypass 4/4, L1TF 3/3, stale-data assist forwarding 3/3, branch target injection 1/1, return misprediction 1/1, as positive/negative), any missed positive or any negative labelled leak **demotes the class**: its labels reach tier C at most in that round. The primary rule is not rejected for those classes. A later round re-checks the class with its new voters, under its own amendment.

Reason: "Controls counted for rejection" (`.scratch/label-verification-replan/issues/38-controls-counted-for-rejection.md`). Read literally, §5 counted uncovered controls as misses. The harness can wrap only 20 of the 58 Kocher positives today, and the 14 Revizor positives have Revizor as their only voter. So the rule would have been rejected for lack of coverage, not for wrong answers.

### 2026-12-08 (third): ten repetitions for flaky; what a Revizor repetition is

Item amended: §2 item 2 (flaky) and §6 (flaky split distribution). No audit number exists yet. Flake-rate measurements are not audit numbers: they were taken on a sample of the hardware labels, not joined to any pair.

1. **N = 10.** Revizor and the harness run each sample 10 times, not 5. Any split, even 9 of 10, is flaky. The §6 split distribution runs from 1 of 10 to 9 of 10.
2. **What a repetition is.**
   - A Revizor repetition replays the label's recorded inputs with the same program and configuration (`rvzr reproduce -i`). Nothing is seeded, so repetitions differ only in what the hardware does. "Fresh seeds" does not apply to Revizor.
   - A harness repetition is a separate process with a fresh secret, as before.
   - Recorded inputs that stop triggering are a flake mode of their own. It is reported separately from noise, as seen once on an MDS program in "MDS one-boot replay experiment".
3. **Labels made with 3 runs** (all existing hardware labels) are topped up to 10 before they vote. Their 3 recorded replays count toward the 10 when program, configuration, recorded inputs and executor build match (they are the same replay), so 7 more runs are needed. Until then they count as uncovered, never as labelled.

Reason: "Revizor flake re-run" (`.scratch/label-verification-replan/issues/11-revizor-flake-rerun.md`, data in `oracle/revizor/results/flake_rerun_261203/`). On 336 sampled cells with 10 repetitions each, 54 were flaky. Within the first 5 repetitions only 42 of them showed a split, so 5 runs would miss about 1 flaky cell in 5.

### 2026-12-08 (fourth): the audit runs per class, with voters frozen per round

Item amended: §2 (who votes) and §6 (report). No audit number exists yet. This records the decision of "Which vulnerability classes this effort pursues" (`.scratch/label-verification-replan/issues/27-class-scope.md`).

1. **Per class, per round.** The cross-tool agreement audit runs one mechanism class at a time. Each class is reported on its own, by mechanism name: PHT, store bypass, branch target injection, return misprediction, L1TF, stale-data assist forwarding. RETBLEED, BHI and INCEPTION rows are shown as unverified class only.
2. **Round 1 voters, frozen now** (from the voting matrix in "Verdict mapping onto the leak definition", less the voters that have not passed their gate):

   | Class | Round 1 voters |
   |---|---|
   | PHT (V1, and "V4" rows with a conditional branch) | harness contract front end; Spectector upstream through the translation layer (judge rules J1–J3); Revizor (10 replays) |
   | store bypass | harness contract front end, on boots with the SSBD `prctl` |
   | branch target injection | Revizor (mitigations-off boot only); Spectector-Combined `-v 2` (only on code with `endbr`) |
   | return misprediction | Revizor; Spectector-Combined `-v 5` (model leak only, abstains on safe) |
   | L1TF, stale-data assist forwarding | Revizor |
   | unknown mechanism (branchless "V4" rows) | Revizor |

3. **Round 2.** Voters that arrive later each need their own dated amendment before their round runs, and are reported in a separate round 2: harness drivers for branch target injection, return misprediction and L1TF, Haunted for store bypass, and a harness wrapper for further sample formats. No class claims a higher tier from round 1 data than its round 1 voters allow.
4. **A label's own source does not vote twice.** Where a tool produced a pair's original label, its fresh run counts as one voter, never as confirmation of itself. For example, Spectector on the injected pairs, whose labels Spectector made through the tainted victim.

### 2026-12-08 (fifth): the V1 hardware top-up runs a sample first

Item amended: §2 (which hardware labels can vote) for PHT round 1. No audit number exists yet. Drawn before any top-up run.

1. **Population.** Every program on either side of a SPECTRE_V1 pair in `pairs_hw` and `pairs_hw_pool2`: 791 pairs, 661 distinct programs, each matched to exactly one archived label cell with 3 recorded runs.
2. **Phase a, the sample.** 200 pairs drawn by `oracle/revizor/scripts/v1_topup.py` (seed 20261208), stratified by pair file and kind, proportional, at least one pair per stratum: 317 programs. The drawn pair ids are in `oracle/revizor/results/v1_topup/topup_meta.json`, sha256 `3a8f3b7b39f880325e4cf94a20f484b7cd22d6b94f2e816cb611da22b3a18ade`.
3. **Phase b.** The other 344 programs, run after phase a in the same launch.
4. **Reporting.** PHT round 1 may report on phase a alone, labelled "sample of 200 of 791 V1 Revizor pairs", once phase a is complete. When phase b completes, the full count replaces it and both are shown. Pairs outside a completed phase are uncovered, never labelled.
5. **Tier.** Revizor is the only round 1 voter on these programs, so they reach tier C at most (amendment 2026-12-08, fourth). The top-up makes those labels flake-checked; it does not verify them.

### 2026-12-11: PHT round 2, Spectector upstream on the V1 hardware programs

Item amended: §2 voters for PHT, round 2 (amendment 2026-12-08, fourth, item 3). The round 1 report exists and is unchanged by this amendment; no round 2 number exists. Written before any Spectector run on these programs. Only static translation coverage (no verdict) was measured first: 243 of the 664 programs translate without loss.

1. **Programs.** The 664 programs of the V1 hardware top-up (phases a, b: the 661 programs on either side of a SPECTRE_V1 pair in `pairs_hw` and `pairs_hw_pool2`; phase c: the 3 V1 positive controls), identified by the `asm_sha256` in `oracle/revizor/results/v1_topup/{a,b,c}/plan.jsonl`.
2. **Translation.** Revizor Intel text -> `oracle/revizor_asm.load_program` -> Intel to AT&T, which must assemble to identical machine code -> the translation layer (`oracle/translate/spectector_run.run_batch`, lossless rewrite only). A program that loses information (today: overflow, parity and sign conditions, `jrcxz`) abstains with the loss as its reason. No unsound option (`--skip-uns`) is used.
3. **Entry and policy.** Entry at pc 0, the start of the test case. Revizor programs declare no public inputs, so by rule J3 no policy is passed (Spectector's default). Basis: Revizor's contract (CT-SEQ: load/store addresses and program counter on the sequential path) and Spectector's speculative non-interference with no public inputs ask the same question: do inputs with equal sequential observations give equal speculative observations?
4. **Judge.** Rules J1 and J2 as round 1. Two runs at 300 s; a split is flaky; a run killed at 300 s gets one more pair at 3,600 s.
5. **Independence.** Spectector made none of these labels, so it is an independent second voter beside Revizor (item 4 of amendment 2026-12-08, fourth, does not apply).
6. **Known differences, used as disagreement categories, never to drop a program.** Spectector observes exact addresses, the hardware observer cache lines; Revizor samples inputs, Spectector covers all inputs symbolically; Spectector's speculation window is its default, the hardware's is the reorder buffer.
7. **Reporting.** PHT round 2 is reported separately (`oracle/audit/results/pht_round2/`), with all round 1 voters plus this one, under the same primary rule, rejection tests and predictions (§7: Spectector/Revizor raw agreement ≥ 85% on co-adjudicated programs; Spectector abstain share on `pairs_hw` ≥ 30%). The hardware programs are under 10% of the audited V1 set, so this voter alone cannot pass the second rejection test; that is stated in the report.

### 2026-12-13: PHT round 3, Revizor's inputs made secret for Spectector

Item amended: item 3 of amendment 2026-12-11 (entry and policy) for a new round, PHT round 3. Written after the round 2 report and before any round 3 run. Reason: round 2 showed the basis of item 3 is wrong. Upstream Spectector holds every initial register public, in its source (`spectector_noninter.pl`, `rename_symspec`: "all registers in initial configuration are implicitly low"); `--low` can only add public items. Revizor's inputs include registers and flags, so on Revizor programs Spectector asked a narrower question than Revizor. Round 2 saw this in 4 of its 5 disagreements; that motivated this round, and the change below is derived from Revizor's source, not from any program's verdict. Rounds 1 and 2 stand as reported.

1. **What Revizor's inputs are.** Revizor df67198 (`rvzr/model_unicorn/model.py`, input loading; `rvzr/arch/x86/target_desc.py`, `usable_registers`): the sandbox memory areas (main, faulty), the general registers `rax rbx rcx rdx rsi rdi`, and EFLAGS. `rsp`, `rbp` and `r14` (sandbox base) are set to fixed layout addresses; the other registers are not inputs. SIMD registers are inputs too, but Spectector does not model SIMD, so any program using them already abstains.
2. **Input prologue.** Before the program's first instruction, a fixed prologue (`oracle/translate/revizor_inputs.py`) loads each of `rax rbx rcx rdx rsi rdi` from its own address in a memory region outside the program, and sets Spectector's flag state from two more words of that region with one `cmp` (Spectector keeps flags as the two operands of the last compare, `c1` and `c2`, in `muasm_translator/src/x86_to_muasm.pl`; the prologue makes both secret). Spectector holds all memory secret when no policy is passed, so these inputs become secret. The prologue's loads are at constant addresses, so they add the same observation to both runs and cannot cause a leak verdict alone. `rsp`, `rbp`, `r14` and the rest stay public, which matches Revizor fixing them. No policy is passed (J3 unchanged). Entry is the prologue's first instruction. The program text after the prologue is the translation layer's output, unchanged and still under its identical-machine-code rule; the prologue is part of the harness, like a configuration file, and is reported as such.
3. **Gate before any program is run.** The prologue is checked first on hand-written Revizor-shaped probes with known answers, committed with expected verdicts before they are run (`oracle/translate/probes/revizor_inputs/`):
   - a load indexed by an input register, under a branch on a secret, no fence: leak (round 2 setting: safe);
   - the same with the index loaded from sandbox memory: leak (both settings);
   - the first probe with `lfence` after the branch: safe;
   - a load indexed by an input register on the sequential path only: safe;
   - a load whose index is chosen by a `cmov` on the input flags, under a branch on a secret: leak (round 2 setting: safe);
   - the same with `lfence` after the branch: safe.
   Each probe runs with and without the prologue. If any probe with the prologue gives a verdict other than its expected one, round 3 does not run and the result is reported as a failed gate. The 3 Revizor V1 positive controls cannot serve here: all 3 lose information in translation (`cmovno`, `sets`, `cmovo`) and abstain.
4. **No `lock` rewrite.** Dropping a `lock` prefix changes the machine code, so the translation layer's identical-machine-code rule refuses it. Programs with `lock` keep abstaining. Coverage is therefore expected to stay near round 2's (14 of 664 judged); round 3 changes what Spectector asks, not how many programs it can read.
5. **Everything else as round 2.** Programs, translation, judge (two runs at 300 s, a split is flaky, a killed run gets one more pair at 3,600 s), independence, known-difference categories (items 1, 2, 4, 5, 6 of amendment 2026-12-11). Round 3 replaces round 2's Spectector vote on these programs; it is not added as a third voter.
6. **Reporting.** PHT round 3 is reported separately (`oracle/audit/results/pht_round3/`) under the same primary rule, rejection tests and §7 predictions, with a table of every program whose Spectector verdict changed from round 2 and why. The hardware programs are under 10% of the audited V1 set, so this round alone cannot pass the second rejection test; the report says so.

### 2026-12-13 (second): planted-pointer front end for the injected V1 pairs

Item amended: §2 voters for PHT, for a new round, PHT round 4 (amendment 2026-12-08, fourth, item 3). Written before the front end exists and before any lift or hardware run of it. Ticket: "Planted-pointer front end for pointer-chasing gadgets". Reason: the contract front end reads secrets only through `array2[secret * 512]` and wraps 0 of the injected pairs, whose cores chase pointers or index by a byte; so their only voter is Spectector, which made their labels.

1. **Programs.** The tainted-victim programs Spectector judged for the injected V1 pairs (`render_spec_gate_tainted`; the same programs and key mapping as `oracle/archleak/tainted.py`), all four injected pair files. Machine code of the victim is unchanged; only its link addresses are fixed (below).
2. **World.** The victim runs in the concrete world `oracle/archleak/tainted.py` already uses for the broken check, at the same virtual addresses: data at 0x300000 (`sz` at 0x300000, `arr` at 0x300040, the 32-byte secret region right after `arr`, other symbols 0x100 apart from 0x301000), victim code at 0x400000, the victim's own frame and stack (64 KB, 1 MB) as it sets them, all other memory below 8 MB zero. The harness's own code and data live above 1 GB. Addresses the world reaches below zero (the top page) do not exist on hardware.
3. **Lift (Mac, Unicorn, before any hardware run).** Per program, with `sz` raised so the in-bounds side runs architecturally on an out-of-bounds `x` (the path the mispredicted branch would take):
   - plant mode: every aligned 8-byte word of the plant window holds the planted value (word mode), or every byte does (byte mode); the plant window is the secret region and the memory after it up to 2 KB past `arr`;
   - for `x` from 16 up, the first `x` and mode for which some memory access's address is a function of the planted value is the program's attack input; that access is the **transmit**, and its kind is **load** or **store**;
   - **alphabet**: planted values whose transmit lands on a distinct cache line, at most one line per 4 KB page and no two pages adjacent where the transmit allows it (otherwise lines at least 2 apart), on no line any other access of the attack path or of any in-bounds run touches, and inside the world; at most 64 values; drawn by a fixed seed;
   - **abstain** (never run) if: no `x` below 2 KB gives a transmit ("no cache transmit"; branch-only cores fall here), the alphabet has fewer than 4 values, or an in-bounds run or the attack path architecturally reaches an address that does not exist on hardware;
   - **broken** if an in-bounds run's or the architectural out-of-bounds run's trace depends on the planted value (the archleak rule, applied to this plant).
   The lift's output (attack input, mode, transmit kind, alphabet, line per value, whether page 0 is needed) is committed before the hardware run.
4. **Measurement.** Like the contract front end's V1 attacker: `train_per` = 5 in-bounds calls per out-of-bounds call, the `sz` line flushed before each call, 200 rounds per trial. A trial plants one value drawn uniformly from the alphabet, flushes the alphabet's lines, runs the rounds and reloads the alphabet's lines in shuffled order. The trial's reading is the line with most hits, if it has at least max(4, rounds/100) hits. 32 trials per process. Test 2 mistrains; test 1 calls only the out-of-bounds input (no mistraining). Prefetchers stay in their normal state, as for the contract front end. If any program needs page 0, the launcher sets `vm.mmap_min_addr` to 0 for the run and restores it in its exit trap; that is recorded in the run's environment.
5. **Verdicts.** A process recovers if at least r_K of its 32 readings equal the planted value, where r_K is the smallest r with P(Binomial(32, 1/K) ≥ r) < 1e-6 for alphabet size K (the contract front end's chance level). Seed, test and sample rules exactly as the contract front end (5 seeds; leak = test 2 recovers on all 5 and test 1 does not; broken = test 1 recovers; safe = no recovery and a same-boot positive control of the same transmit kind succeeded at the start and the end of the run; any split = flaky; otherwise abstain). Every verdict carries the flag `planted_pointer` and the transmit kind.
6. **Controls, added to the registry before the run.** Own tainted-victim programs rendered by the same `render_spec_gate_tainted`:
   - positive, load: a two-load pointer chase (`movq -8(%r15), %rcx ; movq -24(%rcx), %rdx`);
   - positive, load: a byte index at scale 8 into a register-held table;
   - positive, store: a pointer chase ending in a store through the loaded pointer;
   - negative: each positive rendered `fenced` (lfence after the bound check);
   - negative: a body that loads through the attacker's pointer and never dereferences the loaded value;
   - broken: a body that reads the plant window on the architectural side as well.
7. **Gate, per transmit kind.** A transmit kind becomes a voter only if, in one boot, every positive control of that kind leaks, every negative control is safe or abstains with no recovery, and the broken control is broken. A kind that fails does not vote, and its programs are reported as not run. Expected weak point, written down now: a speculative store may leave no cache footprint, in which case the store kind fails.
8. **Independence and reporting.** Hardware recovery made none of these labels, so where the front end votes it is an independent second voter beside Spectector (which made the labels and counts once). PHT round 4 is reported separately (`oracle/audit/results/pht_round4/`), under the same primary rule, rejection tests and §7 predictions, plus the lift's coverage (programs per abstain reason) and the gate table. Predictions, written now: the gate passes for loads (≥ 50% confidence, not higher: the Revizor adapter, a similar readout, failed); fewer than half the injected programs get a transmit (many cores only branch on the secret).

### 2026-12-13 (third): public memory around `arr` for the planted-pointer front end

Item amended: item 2 of amendment 2026-12-13 (second), "all other memory below 8 MB zero". Written after lifting only the front end's own controls (no injected program lifted, no hardware run). Reason: in word mode the in-bounds (training) runs read public words around `arr` (zeros in the archleak world) and dereference them with negative displacements, which reaches addresses below zero; the i5 cannot map those, so even the pointer-chase positive control would fault on its training path. In Spectector's tainted configuration this memory is not concrete (only the zero zone, frame and stack are), so it is a free public input, and any concrete value is a legitimate instance of the program's world.

1. In word mode only, every aligned word of [arr - 512, arr + 16) except `sz` holds the address 0x610800 (the middle of a mapped page no alphabet uses). Byte mode keeps zeros.
2. The same fill is used by the lift, the broken check under the plant, and the i5 run. It is the same for every planted value, so it cannot make the architectural path depend on the plant.
3. Programs that still reach unmappable memory architecturally (for example a negative displacement off a register the wrapper sets to 0) abstain as item 3 says.

### 2026-12-13 (fourth): which in-bounds inputs the planted-pointer front end trains with

Item amended: item 4 of amendment 2026-12-13 (second), which did not say which in-bounds inputs train. Written after lifting only the front end's own controls. The training inputs are the in-bounds `x` (0 to 15) whose architectural run, under the public fill, neither faults nor reaches unmappable memory, as found by the lift; training cycles through them. A program with none abstains. The broken check still covers every in-bounds `x` that runs and the attack input.

### 2026-12-17: the first planted-pointer run is void; the driver writes every world page

Item amended: item 4 of amendment 2026-12-13 (second), measurement. Written after the first i5 run (`default_261217_142331`, staged from `16741dc1e`) and before any rerun.

What was seen before writing this: the controls' readings, the gate table, the count of program processes that crashed (383 programs crashed in test 2 on every seed, 7 of them in test 1 as well), and the assembler warnings in the build log. The scorer withheld every program verdict because the gate failed, and no program's readings were looked at.

What went wrong: both word-mode positive controls, and both word-mode fenced negatives, hit on every alphabet line in about 200 of 200 rounds in both tests, so nothing could be read. The byte-mode controls behaved as item 6 predicts (the positive leaked on all 5 seeds, the fenced negative did not recover, the broken control was broken). Cause: the driver maps the world as private anonymous memory and never writes the pages that hold word-mode alphabet lines (one line at offset 0 of each of 64 pages between 0x620000 and 0x7F0000). Linux backs a page that is only read with its single shared zero page, so the 64 lines were one physical line, and the first reload in each round made all of them hit. Byte-mode alphabets sit inside the plant window, which the driver writes every round, so they were unaffected.

1. The driver writes one byte to every page of the world right after mapping it, so every page has its own frame. Nothing else changes: lift, alphabets, training inputs, thresholds, seeds, gate and predictions stay as amended on 2026-12-13.
2. Run `default_261217_142331` is void in full, controls included; none of its numbers is reported as a result. It is kept, with this amendment, as the record of why it was rerun.
3. The whole session (both positive controls at start and end, the controls, every staged program) is rerun once with the fixed driver. If the gate fails again, the failure is the result; there is no further fix-and-rerun under this amendment.
4. A process that crashes is recorded as `abstain_crashed`, as the scorer already did.

### 2026-12-17 (second): post hoc analyses of PHT round 4

Written after PHT round 4 was reported and after a read-only review of it, before any number of the analyses below exists. All are **post hoc and exploratory**: none replaces round 4's primary-rule result, and each is reported in `oracle/audit/results/pht_round4_posthoc/` beside round 4, never instead of it.

What was seen before writing this: round 4's report and disagreements; that Spectector's re-run agrees with the label it made on every adjudicated injected side; that every verified-safe injected program is a `barrier` or `fence` twin; that 380 of 1,466 `barrier` leak sides contain, before the fence, a conditional jump whose target is the next instruction (counted with a regex, an upper-bound screen).

1. **Label source out of the quorum.** Round 4 re-scored with the verifier that produced a set's labels removed from the vote on that set (Spectector on `injected` and `injected2`), under the same primary rule. Reported as the verified share and the per-set buckets.
2. **Cluster bootstrap.** The agreement statistics recomputed with a bootstrap that resamples whole clusters (programs sharing an injected core), 10,000 resamples, seed 20261217.
3. **Pointer recoveries as model leak.** Round 4 re-scored with the planted-pointer front end's `leak` mapped to `model_leak` (mechanism named, as for the Revizor-program adapter). Reported side by side with item 1 and with both changes together.
4. **Degenerate-branch control.** For every `barrier` leak side whose only use of the out-of-bounds value before the fence is a conditional jump to the next instruction (judged by a script; the script is committed before it runs), the jump is removed and the program re-judged by Spectector with round 4's judge settings. A program that becomes safe once the jump is removed gets the new disagreement category **label error** (the label rests on an observation with no control-flow difference); the category is added for this analysis and for later rounds, not applied to round 4 retroactively.
5. **Lift input disclosure and sensitivity.** The planted-pointer lift tried only `x` in {16, 272, 1040} (`lift.py`, `XS`), not every `x` from 16 up as amendment 2026-12-13 (second), item 3, says; this item records that narrowing. Sensitivity: the lift is re-run on the Mac with every 8-byte-aligned `x` from 16 to 2,040, and the report counts programs whose transmit or wrappability changes. No hardware rerun under this item.

### 2026-12-17 (third): non-PHT round 1 tops up a pre-registered sample

Item amended: §2 (which hardware labels can vote) for round 1 of the classes other than PHT (L1TF, stale-data assist forwarding, unknown mechanism, and the controls of store bypass, branch target injection and return misprediction). No audit number exists yet for these classes: no Revizor verdict has been joined to a non-PHT pair. Drawn before any top-up run. Ticket: "Cross-tool agreement audit on the pairs".

1. **Population.** Every L1TF, MDS and SPECTRE_V4 pair in `pairs_hw` and `pairs_hw_pool2`, all labelled by hardware: L1TF 838 pairs (841 distinct programs), MDS 516 (510), SPECTRE_V4 661 (738). Each side is matched to exactly one archived label cell with 3 recorded runs. There are no branch target injection or return-misprediction pairs.
2. **Class mapping.** MDS is stale-data assist forwarding. Every SPECTRE_V4 pair program has no conditional branch, so by amendment 2026-12-05, item 2, it is class unknown mechanism (Revizor sole voter); a program with one would be PHT and leave this round. The six Revizor SPECTRE_V4 controls (`revizor/SPECTRE_V4/violation-260907-{191158,191436,191654}/{original,fence_all}`) have no conditional branch in their archived `program.asm` either, so they are unknown-mechanism controls (3 positive, 3 negative), not store bypass. Store bypass keeps own/V4-1 (positive) and own/V4-2 (negative), with the harness contract front end's verdicts from the default boot only (the SSBD `prctl` exists there; the `mitigations=off` run never counts). This replaces the "store bypass 4/4" count in amendment 2026-12-08 (second), item 4, by store bypass 1/1 and unknown mechanism 3/3.
3. **The sample.** 100 pairs per class drawn by `oracle/revizor/scripts/class_topup.py` (seed 20261217, one generator, classes in the order L1TF, MDS, SPECTRE_V4), stratified by pair file and kind, proportional, at least one pair per stratum (the same `stratified()` as the V1 sample). Programs are counted once by `asm_sha256`. Sample: L1TF 100 pairs, 179 programs; MDS 100 pairs, 178 programs; SPECTRE_V4 100 pairs, 187 programs. The drawn pair ids are in `oracle/revizor/results/class_topup/topup_meta.json`, sha256 `817fb8cc7bf081d995367155ae2c6bdbb60b7f5829808728c7e22a16f1172203`.
4. **Existing 10-replay data that count.** A program with 10 SMT-on replays in the Revizor flake re-run (`oracle/revizor/results/flake_rerun_261203/`, same program, configuration, recorded inputs and executor build) is not run again: those 10 replays are its 10, and its 3 recorded label runs are not added. This covers 6 L1TF, 10 MDS and 9 SPECTRE_V4 sample programs, and 2 controls (`revizor/SPECTRE_V4/violation-260907-{191436,191654}/original`). Flake re-run verdicts on programs outside the sample are reported as context, never as labels.
5. **Phases**, run back to back in one launch (`oracle/revizor/scripts/class_topup_launch.sh`), 7 new SMT-on replays per program on top of the 3 recorded runs:
   - **s**, the sample: the other 519 programs (173 L1TF, 168 MDS, 178 SPECTRE_V4), about 96 h at about 95 s per run;
   - **c**, the controls: the 12 Revizor L1TF, MDS and SPECTRE_V4 control programs (originals and `fence_all`) that phase s does not run and the flake re-run does not cover, about 2 h.
6. **Verdict per program**, as for V1 (amendment 2026-12-08, third; `oracle/audit/sources.revizor_cells`): 10 of 10 violate → model leak; any split → flaky; any error → unrunnable; 0 of 10 → safe only if a program of the same class violated in every boot of the new runs and the input classes stay at or above 90% of the original's, else abstain (or unrunnable for the input classes, ticket 25).
7. **No 10-replay Revizor vote on V2 or return misprediction.** The Revizor upstream `spectre_v2` and `spectre_ret` controls were run on hardware with 4 seeds (ticket "V2 rerun with IBRS off"), not as 10 replays of recorded inputs, so Revizor does not vote on them in round 1. Spectector-Combined has not been run on them. They are reported as uncovered.
8. **Reporting.** Round 1 for these classes reports the sample only, labelled "sample of 100 of N pairs" per class, once phases s and c are complete. Every pair outside the sample is uncovered, never labelled. Revizor is the only round 1 voter on these programs, so they reach tier C at most (amendment 2026-12-08, fourth); controls demote a class, they do not reject the primary rule (amendment 2026-12-08, second, item 4). An interim snapshot written before the top-up runs is titled as interim and is not the round 1 result.

Reason: owner decision 2026-12-17. Topping up the full population (about 2,000 programs) would take about 14 days of the i5 for labels that can reach tier C at most; a pre-registered sample of about 100 pairs per class (about 4 days) measures their flake rate and tier C coverage at a fraction of the cost.

### 2026-12-18: PHT round 5, exact rewrites (A0+A1) for Spectector on the V1 hardware programs

Item amended: item 4 of amendment 2026-12-13 (no `lock` rewrite) and item 2 of amendment 2026-12-11 (translation: lossless rewrite only), for a new round, PHT round 5. Written after the round 4 report and the coverage census (`oracle/translate/coverage_plan/`, commit e19cabe42), and before any Spectector run on a rewritten V1 hardware program. Owner go-ahead 2026-12-18 for tiers A0 and A1 only, on the Mac. Ticket: "Spectector rewrites A0+A1 for the V1 hardware programs". Rounds 1 to 4 stand as reported.

Reason: Spectector judges 14 of the 664 V1 hardware programs because its parser rejects `lock`, `bt*`, `bsf/bsr`, `bswap`, `sets/setns`, `cwtd`/`cltd` and `jnp`, and the translation layer refuses any rewrite that changes machine code. The census predicts up to 265 programs (656 of 1,582 pair sides) once these are rewritten exactly.

1. **The rewrite, rule set `hw-rewrites@1`** (`oracle/translate/rewrite.py`, commit baaff9e16; a fix to the Unicorn harness's handling of locked reads is in the commit that holds this amendment). It applies only to programs that hold one of these instructions; every other program keeps its round 3 row unchanged.
   - **A0:** drop the `lock` prefix (bytes equal after removing `F0`).
   - **A1:** straight-line rewrites, written with 64-bit operations and explicit masks so that Spectector's size-free 64-bit model computes the x86 value:
     - `bt/bts/btr/btc`, immediate or register offset, register or memory base. A register offset on memory addresses `base + (sext(off) >>s log2 w) * (w/8)`; the rewrite computes that address and loads and stores there once. CF goes into Spectector's flag state as `cmp $1, !bit`.
     - `bsf/bsr` by popcount; ZF by `cmp $0, src`; the destination is kept when the source is 0 (a 32-bit destination is zero-extended, as Unicorn does).
     - `bswap` by shifts and masks.
     - `sets/setns` by `cmovs/cmovns`.
     - `cbtw/cwtl/cltq` by `movsbw/movswl/movslq`; `cwtd/cltd/cqto` by shifts and masks. In the 664 programs this unit is `cltd` and `cbtw`. Spectector's table already holds both, translated to a no-op (`clt -> skip`), which is wrong for `cltd`; the census counted them as blockers.
     - `jnp L` by `jp .Lskip; jmp L; .Lskip:`.
   - **Where a rewrite cannot be exact, the program keeps abstaining**, with the reason recorded: a later instruction reads an x86 flag the rewrite does not preserve (bt leaves ZF unchanged; bt and bsf leave other flags undefined; bswap, `cltd` write none), or reads Spectector's flag state (`c1, c2`) with a condition the rewrite does not preserve, or the program uses a scratch register (r8-r13, r15), or the window accounting in item 2 fails.
   - Scratch registers r8-r13 and r15 (unused by Revizor programs) and `rcx` (saved and restored) hold intermediate values. No scratch memory is used.
2. **Window inflation** is a known difference, measured, not ignored. A rewrite adds instructions inside Spectector's speculative window (200 muAsm steps, the default round 3 ran with). Per program the pass records instructions and muAsm steps before and after (the muAsm length model reproduces all 243 round 3 program listings exactly) and the longest muAsm path from each conditional branch to the end. A program abstains if that path is at least 200 steps after the rewrite and the rewrite lengthened it. Measured on the 195 programs that pass item 3 before this amendment: instructions added per program median 20 (mean 27.5, max 96); muAsm steps added median 34 (max 156); longest muAsm path from a branch median 31 before and 51 after (max 59 before, 190 after). No program abstains on the window rule.
3. **Gate, before any program is run** (`oracle/translate/rewrite.py --gate`, results `oracle/translate/results/hw_rewrites_gate.jsonl`):
   - **Unicorn equivalence per rule and operand form** (279 forms: every size and operand kind of every rule, `lock` with every read-modify-write op): original and rewritten one-instruction programs on 1,000 generated inputs each (Revizor-style repeated 32-bit words, random 64-bit words, edge values), compared on registers (scratch registers start random in the rewritten run), sandbox memory, the sequence of memory accesses (kind, address, size, stored value), the control-flow trace, and the flags each rule claims to define or preserve. Two Unicorn artefacts are handled and disclosed: a `lock`-prefixed read-modify-write is reported as two reads of the same location (one is kept per locked instruction), and Unicorn computes SF and PF wrongly for `lock neg`, so the rewritten `neg` flags are checked against the SDM definition instead. Unicorn is also Revizor's model, so Revizor's own contract traces carry this `lock neg` flag error.
   - **Spectector verdict probes** (`oracle/translate/probes/hw_rewrites/`, 49 probes, expected verdicts committed in baaff9e16 before any probe ran), with the `revizor-inputs@1` prologue and round 3's command and judge. Per rule: the rewritten instruction feeding a load address under a mispredicted branch: leak; the same with `lfence`: safe; off the transmit path: safe. Plus: a `bt` register offset on memory where only the bit-string address carries the secret: leak (and with `lfence`: safe; constant offset: safe); a locked RMW between branch and transmit, and a locked RMW as the transmit: leak for Spectector. Every probe must give its expected verdict on rewritten text, or round 5 does not run. The same probes without the rewrite are recorded as the blind spot (abstain; `cltd` safe, because Spectector models it as a no-op).
   - **Per-program equivalence** (`oracle/translate/rewrite_programs.py`, results `oracle/translate/results/hw_rewrites_programs.jsonl`): each rewritten program against its original in Unicorn on the program's recorded Revizor inputs (`input_*.bin` of its violation directory) topped up to 1,000 generated inputs. A program that differs on any input does not run and abstains.
   Measured before this amendment: Unicorn 279 of 279 forms equivalent on 1,000 inputs each; Spectector probes 49 of 49 rewritten probes give their expected verdict, and 49 of 49 originals give the expected blind-spot verdict (results file above). Gate passed. Two harness defects were found and fixed before the gate result above: Unicorn zero-extends a 32-bit `bsf/bsr` destination even when the source is 0 (the rewrite now does the same), and the first version of the locked-read handling merged a locked instruction's read with an identical read of the previous instruction.
4. **Programs.** The 664 programs of rounds 2 and 3 (1,585 rows: pair sides and controls). Measured by the pass and per-program check before this amendment:
   - **ready, run in round 5: 195 programs (475 rows).** Rules they rest on (programs): `lock` 169, `bt*` 146, `bsf/bsr` 61, `sets/setns` 24, `movs` sign extension 13, `bswap` 12, `cltd` 7, `jnp` 7. 169 of the 195 hold a dropped `lock`; 26 do not.
   - rewrite abstains: 146 programs (344 rows), mostly a later read of ZF after `bt*`, or of Spectector's flag state after `lock`/`bt*`/`bswap`/`cltd`, and 12 `sets/setns` with a memory destination (not written in A1).
   - Unicorn mismatch: 5 programs (12 rows). All five are a `jnp` reading the parity flag of a `lock neg`, where Unicorn's PF is wrong; with the original's `lock` dropped, all five are equivalent. They keep abstaining. Revizor's contract model is Unicorn, so its contract traces for these five programs carry the same error.
   - still blocked by other instructions (division, tier B, unsupported operands): 262 programs (613 rows), unchanged.
   - unchanged by the pass: 56 programs (141 rows), including the 14 judged in round 3.
   So at most 209 of 664 programs (195 + 14) can be judged in round 5, against the census's upper bound of 265.
5. **Run.** Spectector upstream, pinned image (`oracle/verifier_versions.json`), local Docker, one container per program, entry pc 0, no policy (J3), `revizor-inputs@1` prologue (amendment 2026-12-13), judge J1-J3, two runs at 300 s (a split is flaky), a run killed at 300 s gets one more pair at 3,600 s. Output `oracle/audit/inputs/hw_spectector_r5.jsonl`: round 3's rows, with the rewritten programs' rows replaced; each row records the rewrite version, the rules it rests on and its window accounting.
6. **Same voter.** A0+A1 is the same Spectector voter as rounds 3 and 4, reading more programs; it replaces round 4's Spectector vote on these programs and is not added as another voter. Round 5 otherwise uses round 4's inputs unchanged (harness = planted-pointer front end, broken check, samples; the Revizor control samples take their Spectector vote from round 5).
7. **Known differences, used as disagreement categories, never to drop a program** (in addition to item 6 of amendment 2026-12-11):
   - **dropped `lock`**: a locked read-modify-write orders memory like `mfence` on Intel, so later loads can be held back; hardware may leak less than Spectector predicts after a dropped `lock`, the same kind of difference as the `shifted` variants. A disagreement "Spectector model leak, Revizor safe, with a locked instruction between the branch and the transmit" gets this category. The report gives agreement with and without lock-bearing programs.
   - **window inflation**: a rewrite that lengthened the speculative path (item 2).
   Every verdict is reported stratified by the rules it rests on.
8. **Predictions, written now:**
   - Spectector judges (model leak or safe) at least 90% of the programs it runs in round 5; no program is flaky (deterministic re-run).
   - Spectector and Revizor raw agreement on co-adjudicated V1 hardware pair sides: at least 85% (§7), over all co-adjudicated sides and over the rewritten stratum alone.
   - Agreement in the lock-bearing rewritten stratum is no higher than in the lock-free stratum, and the "Spectector leak, Revizor safe" disagreements, if any, mostly carry a dropped `lock` between branch and transmit or are `shifted`/fence-before-branch variants.
   - The 14 programs judged in round 3 are not rerun; their verdicts are unchanged.
9. **Tier B is a separate group, later.** The owner's condition (plan section 4, item 3): tier B (overflow and parity substitutions) runs only as its own stratum and only if the A0+A1 stratum agrees with Revizor at least 83% (round 3's raw agreement) on co-adjudicated programs. That decision needs its own amendment; this round does not run tier B, A2 (division) or C.
10. **Reporting.** PHT round 5 is reported separately (`oracle/audit/results/pht_round5/`) under the same primary rule, rejection tests and §7 predictions, with the rewrite coverage, the window accounting, the strata of item 7 and the predictions of item 8. Disagreements go to `disagreements.jsonl` with who read them. At most 209 hardware programs can be judged, so even if every one were verified the verified share would be at most (394 + 209) of 7,377 = 8.2%, under the 10% of the primary rule; the report says so.

### 2026-12-18 (second): PHT round 6, exact flag rewrites (hw-flags@1) for Spectector on the V1 hardware programs

Item amended: amendment 2026-12-18 (PHT round 5), items 1 and 4, for a new round, PHT round 6. Written after the round 5 report and ticket 50's fault confirmation and census (commits dcdd8225f, d1e7debc6, 62d5bb6b7), after the gate below, and before any Spectector run on a program rewritten by hw-flags@1. Owner go-ahead 2026-12-18 ("build hw-flags@1 and run PHT round 6 on the Mac"). Ticket: "Exact flag rewrites for Spectector (PHT round 6)". Rounds 1 to 5 stand as reported.

Reason: upstream Spectector keeps one flag pair (`c1, c2`). `cmp`/`test` set it exactly; `add adc sub sbb xor shl shr sar inc dec not` set `c1` = result, `c2` = 0, so CF and OF are lost (`jb` is never taken, `jae` always); `neg and or mul imul` set nothing (stale); `adc` drops its carry-in; parity is never exact; `js`/`jns` after `cmp` read signed `<`. Ticket 50 found a mis-modelled branch in 72 of the 199 programs judged in round 5, including all 17 "Spectector safe, Revizor leak" disagreements.

1. **The rewrite, rule set `hw-flags@1`** (`oracle/translate/flags.py`), composed with hw-rewrites@1 (version string `hw-rewrites@1+hw-flags@1`). Derived from x86 semantics (Intel SDM) only.
   - **Fixed readers.** A flag reader (jcc, cmovcc, setcc, adc, sbb) is fixed when the census model (`oracle/translate/flag_fault/census.py`) finds Spectector's condition different from x86's on some path (stale, spurious, const, approx_c, approx_o, approx_sf, parity, carry dropped). Every `set*`, `jp`/`jnp`, `adc` and `sbb` is fixed regardless; this replaces A1.sets and A1.jnp.
   - **Materialised writers.** Every x86 writer that reaches a fixed reader with a flag the reader reads. Its replacement loads each operand once (memory: `leaq` of the address, then one sized load; register: a 64-bit copy), computes the result with 64-bit operations and explicit masks, computes the flags fixed readers need into r15 at their EFLAGS bit positions, and writes the result back (register: 64-bit move or merge; memory: one sized store at the same address). `cmp`/`test` write nothing back. Formulas: add/adc/inc CF = msb((a&b)|((a|b)&~r)), OF = msb((a^r)&(b^r)); sub/sbb/cmp/dec/neg (neg as 0 − x) CF = msb((~a&b)|(~(a^b)&r)), OF = msb((a^b)&(a^r)); logic ops CF = OF = 0; shifts by an immediate count c (1 ≤ c < w): CF the last bit shifted out, OF for c = 1; ZF, SF, PF from the result; `bt*` CF from hw-rewrites@1's bit, ZF kept; `bsf/bsr` ZF = (source = 0); inc/dec keep CF.
   - **Readers.** The condition is computed from r15 into r12; a jcc becomes `cmpq $0, %r12; jne/je`, a cmovcc `cmpq $0, %r12; cmovne/cmove` (operands unchanged, so a memory source is still loaded), a setcc a 64-bit merge of r12 into the byte (one byte store for memory), adc/sbb take the carry-in from r15.
   - **Closure.** Every inserted block clobbers the x86 flags and Spectector's `c1, c2`, so a reader whose flags flow through one is fixed too, to a fixed point. After the rewrite the census model is rerun on the output; any reader still inexact (operand width aside, ticket 50's separate finding) makes the program abstain.
   - **Abstain** (reason recorded): a fixed reader that can read the program's initial flags, or a flag x86 leaves undefined after its writer; a writer the pass does not model (mul, imul, rotates, shifts by `%cl`, a count of 0 or at least the width, division); a high-byte register in a rewritten instruction; scratch registers r8-r13, r15 in the program; a `loop*`/unknown jump target; window inflation (item 2); a static loss after the rewrite; any Unicorn mismatch (item 3). **Tier B stays out:** a program holding a condition Spectector does not model at all (overflow on any reader, parity on cmov/set; the translation layer's losses) abstains, because restating those is tier B, which amendment 2026-12-18 item 9 keeps for its own amendment.
   - Values of materialised writers are now computed exactly at their operand width (round 5 left them to Spectector's size-free model); unmaterialised instructions are unchanged.
2. **Window inflation** is much larger than in round 5 and is reported, not hidden. Measured on the 233 programs that pass item 3: instructions added per program median 104 (max 193); muAsm steps added median 151 (max 304); the longest muAsm path from a conditional branch to the end median 33 before and 108 after (max 62 before, 196 after). The round 5 rule stands (abstain if that path reaches 200 steps after the rewrite and the rewrite lengthened it): 14 in-scope programs abstain on it.
3. **Gate, before any program is run** (`oracle/translate/flags_gate.py`; results `oracle/translate/results/hw_flags_gate_unicorn.jsonl` and `hw_flags_gate_spectector.jsonl`):
   - **Unicorn per form:** 415 writer forms (every family, size, operand kind; shifts at counts 1, 3, w−1; bt*/bsf with a ZF reader after; inc between a writer and a CF reader; adc chains) followed by readers that store or branch on CF, ZF, SF, SF^OF and PF, and 222 reader forms (every condition of jcc, cmovcc to register and memory, setcc to register and memory, after `neg`, `and`, and `sub; not`), original against rewritten on 1,000 generated inputs each, compared on registers, sandbox memory, memory-access sequence and control-flow trace. Result: 637 of 637 equivalent.
   - **Mutation:** the same writer forms with one formula broken (CF read one bit low) must fail. 110 of 129 mutated forms fail, and every family (add, adc, sub, sbb, cmp, neg) fails on at least one form; the ones that pass are degenerate (x − x, fixed immediates whose two top bits agree).
   - **Spectector probes** (`oracle/translate/probes/hw_flags/`, 73 probes, expected verdicts committed in fb0d1727a before any probe ran): per writer or reader family a leak / lfence / public-address triad, data readers (adc carry, sbb, cmov, set) feeding a load address, and 4 conditions constant on x86 (the pass must not create a leak). 73 of 73 rewritten probes give their expected verdict. Originals: 70 of 70 predicted verdicts as predicted (3 parity probes not predicted). Ticket 50's 19 flag-fault probes after the pass (`regression.json`, committed in fb0d1727a): 19 of 19 as expected (fixed probes give the x86 verdict; `b_adc_jae_taken` and `f_neg_cmp_js` abstain by design; exact probes unchanged).
   - **Per program** (`oracle/translate/flags_programs.py`, `oracle/translate/results/hw_flags_programs.jsonl`): each rewritten program against its original in Unicorn on its recorded Revizor inputs (median 200) topped up to 1,000. 233 of 233 equivalent.
   Gate passed.
4. **Programs.** Scope (ticket): the 199 programs Spectector judged in round 5 plus the 140 whose hw-rewrites@1 pass abstained on a later flag read; 339 programs. Measured before this amendment:
   - **ready, run in round 6: 233 programs** (168 judged in round 5, 65 newly readable). Rules they rest on (programs): dropped `lock` 193, `bt*` 167, `bsf/bsr` 58, `bswap` 27, `cltd`-type 19, `movs` 13; 14 rest on hw-flags@1 alone.
   - **abstain: 106 programs**: tier B condition 64, unsupported writer (`imul`/`mul`) 24, window inflation 14, `loopne` 4. Of these, 31 were judged in round 5.
   - Every program outside the scope keeps its round 5 row.
5. **Run.** As round 5: Spectector upstream, pinned image, local Docker, one container per program, entry pc 0, no policy (J3), `revizor-inputs@1` prologue, judge J1-J3, two runs at 300 s (a split is flaky), a run killed at 300 s gets one more pair at 3,600 s (`python3 -m oracle.audit.hw_spectector --round 6`, refuses to run unless the gate files pass). Output `oracle/audit/inputs/hw_spectector_r6.jsonl`: round 5's rows, with in-scope rows replaced; each records the rewrite version, rules, fixed conditions and window accounting.
6. **Programs the pass cannot repair.** The 31 round-5-judged programs in item 4's abstain list hold a mis-modelled flag reader the pass could not restate, so their round 5 verdict rests on the fault: in round 6 they **abstain** ("flag fault not repaired"), with the round 5 verdict kept in the row. The report also gives agreement with those 31 keeping their round 5 verdicts (sensitivity only).
7. **Same voter.** hw-rewrites@1+hw-flags@1 is the same Spectector voter as rounds 3 to 5, reading more programs more faithfully; it replaces round 5's Spectector vote on in-scope programs and is not added as another voter. Round 6 otherwise uses round 5's inputs unchanged (harness = planted-pointer front end, broken check, samples; the Revizor control samples take their Spectector vote from round 6).
8. **Known differences, used as disagreement categories, never to drop a program** (in addition to rounds 3 and 5): dropped `lock` (round 5 item 7); fence right before the branch (speculation-window difference, round 3); window inflation, now large (item 2); every verdict is reported stratified by scope (judged in round 5 / newly readable), by dropped `lock`, by the fixed conditions it rests on, and by the longest muAsm path after the rewrite (below 100 steps / 100 or more).
9. **Predictions, written now:**
   - Spectector judges (model leak or safe) at least 90% of the 233 programs it runs; no program is flaky.
   - Spectector and Revizor raw agreement on co-adjudicated V1 hardware pair sides: at least 85% (§7), over all co-adjudicated sides and over the round 6 stratum alone (round 5: 72.7% on rewritten sides).
   - Of round 5's "Spectector safe, Revizor leak" disagreements on sides whose program runs in round 6, at least 75% become agreements.
   - Fewer than 10% of round 5's agreeing co-adjudicated sides whose program runs in round 6 become disagreements.
   - "Spectector leak, Revizor safe" disagreements, if any, mostly (more than half) carry a dropped `lock` between branch and transmit, a fence right before the branch, or a `shifted` variant.
10. **Tier B stays separate.** Round 6 does not run tier B (overflow and parity on cmov/set), A2 (division), `mul`/`imul` or C. Running tier B needs its own amendment; this amendment does not decide whether round 6's agreement meets item 9's 83% condition of amendment 2026-12-18 for that purpose.
11. **Reporting.** PHT round 6 is reported separately (`oracle/audit/results/pht_round6/`) under the same primary rule, rejection tests and §7 predictions, with the coverage, window accounting, strata of item 8, the sensitivity of item 6, and the predictions of item 9. Disagreements go to `disagreements.jsonl` with who read them. At most 233 hardware programs can be judged, so the verified share is at most (394 + 233) of 7,377 = 8.5%, under the 10% of the primary rule; the report says so.

### 2026-12-19: FastSpec released-gadget audit, sample and voters

Item amended: §2 and §6 for a new population, FastSpec's released gadgets (local copy `oracle/build/ext/fs_sample`, never committed). No verdict exists yet on any sampled file: drawn before any harness, Spectector or broken-check run. Ticket: "FastSpec released-gadget audit". Owner decisions 2026-12-19: about 120 spectre gadgets through the harness on the i5, about 100 benign through Spectector only.

1. **Spectre frame.** Of the 6,000 released spectre files in the local copy: 319 are SpectreGAN output (no seed example, so no harness contract), 3,661 are mutations of a Kocher example the V1 driver does not fit, 26 do not assemble after `gadget_prep`, and **1,994** are in the frame: a mutation (`victim`, `intel`, `clang` prefix) of Kocher example 1, 2, 3, 11 or 13 with exactly one `victim_function` in code (comments do not count; the harness validation's stage rule counted them and dropped every clang mutation of examples 2, 3, 11 and 13) and no undefined symbol beyond the harness's.
2. **Spectre sample.** `oracle/audit/fastspec_audit.py draw`, seed 20261219: 4 files per cell of example × compiler × split (30 cells, none short), **120 files**. File names and sha256 in `oracle/audit/inputs/fastspec_sample.json`, sha256 `474d0068f37d658e488cc976da39a44a80fbf4a7d940435472b5349b615add18`.
3. **Benign sample.** All 1,977 local benign files are the frame. They are objdump listings of whole binaries, not assembler source. 25 files per cell of split × kind (`.so` vs other), **100 files**; in each, one `.text` function with at least 5 instructions, drawn with the same generator (same file). Conversion to AT&T (`objdump_function_to_att`) rebuilds instruction addresses from sizes and accepts a function only when every in-function branch target lands on an instruction start and every rip-relative annotation equals next address plus displacement; calls always go to an external symbol. Before any run: 60 functions convert and assemble, 39 do not (rebuild disagrees with the binary), 1 file has no eligible function. Unconverted ones are coverage ("not run"), never labelled.
4. **Voters, spectre.**
   - Harness contract front end, V1 driver with the register shim (`-DREGISTER_SHIM`, verdicts flagged `register_shim`), default boot only, 5 fresh seeds of tests 1 and 2, with the V1 positive and negative controls in the same boot (§2 fixed points). Harness leak = verified leak (tier A); test 1 leak = broken.
   - Spectector upstream, entry `victim_function`, default policy (no public-inputs configuration: rule J3), judge rules J1–J3, run twice (a split is flaky), timeouts rerun at 3600 s. The known errors in `oracle/blindspot/README.md` (`sfence` false safe; `movz` and missing public-inputs false alarms) are checked per file before a Spectector verdict is counted.
   - Emulator broken check (`oracle/archleak/contract.py`) as §2 step 1's speculation-off evidence alongside harness test 1.
5. **Voters, benign.** Spectector only, as above with entry at the converted function. No hardware voter, so a benign model leak is tier C at most and a benign safe is single-verifier.
6. **Rule.** §5's fallback governs (the primary rule stands rejected for PHT): leak needs hardware, safe needs symbolic. Primary-rule buckets are reported alongside as the stricter view, labelled as such.
7. **Reporting.** Per-file verdict matrix (JSONL, names and verdicts only), bucket counts per cell, and frame-weighted shares (each cell weighted by its frame count) with bootstrap 95% intervals, labelled "stratified sample of 120 of 1,994 eligible released spectre gadgets" and "60 judgeable functions from 100 sampled benign files". Overlap with the 244 FastSpec rows of "Audit of assumed and unsourced rows" is reported, not merged.
8. **Predictions** (written before any run; wrong ones are reported):
   - Harness leak on at least 60% of the 120 spectre files (frame-weighted).
   - Broken (harness test 1 or emulator) on at most 20%.
   - Spectector model leak on at least 80% of the spectre files it judges; it judges at most 60% (ticket 14: 107 of 244 confirmed, 103 abstain).
   - Spectector model leak on at most 10% of the benign functions it judges.

Reason: owner decision 2026-12-19. Measures FastSpec's published labels with the admitted verifiers, as the supervisor asked, without contacting authors.

### 2026-12-19 (second): hard-negative probe set for PHT

Item amended: §2 voters and §6 reporting, for a new population: own tainted-victim programs that are safe for a reason other than a fence (hard negatives), near misses that look hardened but leak, and a plain positive per variant. Approved by the owner 2026-12-19. Written before any verifier ran on the expanded files. Ticket: "Freeze and re-score the PHT verified set" (Path A step 2, plan of record 2026-12-18). Owner decisions 2026-12-19: a **separate probe set**, not the control registry; **expanded** from the 9 drafted programs to about 45 so non-fence pairs can score detectors.

What was seen before writing this: the 9 drafted bodies (commit `22eed9edb`) with their lift, broken check and a 90 s Spectector run on the Mac (only `hn_slh_value_mask` finished, safe; a pointer-compare cmov clamp was dropped after a wrap-around counter-example); the lift on the expanded files (below). No harness run, no Spectector run and no broken check on any expanded file; no detector score.

1. **Programs.** `oracle/controls/hard_negatives/build_expanded.py`: 9 mechanisms (6 hard negatives: sbb index mask, cmov index clamp, power-of-two index mask, SLH value mask, public-index transmit, secret as store data; 3 near misses: mask on the wrong register, mask too wide, bound re-checked with a branch) plus `pos` (the unmasked load and transmit), each in 5 variants that change only how the secret is transmitted or which registers hold it: `b8` (tbl[s·8], as drafted), `b64` (tbl[s≪6]), `b12` (tbl[s≪12]), `ar` (attacker pointer in `%r13`), `rs` (scratch registers renamed). `hn_secret_store_data` has no transmit, so it has no `b64`/`b12`. **48 programs**, all rendered by `render_spec_gate_tainted` (unfenced, attacker on) and compiled as the `PP-*` controls. Word-secret variants were tried first and dropped before any verifier ran, because the lift showed them broken or without a transmit by construction (recorded in the builder's docstring). The `b8` files match the drafted ones apart from the `.file` line.
2. **Frozen.** `oracle/controls/hard_negatives/expanded/manifest.json` (programs, sha256, expected verdict with basis "reasoned", pairs), sha256 `8c2c058ba0e01bcd6b2cc162668cee01086b8fcc3298f76e169fcbf66682c240`. `oracle/controls/controls.json` and its frozen hash are unchanged: these programs are **not** controls. They do not count in §5's rejection tests, they are not part of the planted-pointer gate (that stays the `PP-*` controls of amendment 2026-12-13, second, item 6), and no earlier round is re-scored because of them.
3. **Pairs (43).** Every hard negative with `pos` of the same variant (28, "vs plain"), and each near miss with the hardening it fails to be, same variant (15: wrong register / sbb mask, too wide / power-of-two mask, branch re-check / cmov clamp). Clusters for every interval: the mechanism (10 with `pos`).
4. **Lift (already run, Mac):** 35 of 48 wrappable for the planted-pointer front end (byte mode, load transmit; K = 16 for `b8`/`ar`/`rs`, 64 for `b64`/`b12`), 13 abstain with "no cache transmit" (power-of-two mask, public-index transmit, store data: no plant-dependent address, as designed), none lift-broken. Hardware-runnable pairs: 25 (15 vs plain, 10 near miss). The sbb, cmov and SLH programs are wrappable because the lift emulates misprediction by raising `sz`, which also opens the mask; on the i5 `sz` = 16 and the mask closes.
5. **Voters.**
   - Planted-pointer front end, unchanged (amendment 2026-12-13, second, items 3–5 and the driver fix of 2026-12-17), on the 35 wrappable programs, in a boot where the `PP-*` gate for the load kind passes; 5 fresh seeds, tests 1 and 2.
   - Spectector upstream with the source's own `zero_world_v1` configuration (J3: the rendered source declares it), entry `gadget`, judge rules J1–J3, all 48 programs, two runs at 3600 s on the cluster (a split is flaky).
   - Broken check `oracle/archleak/tainted.py` on all 48.
6. **Rule.** §5's fallback governs, as for the frozen set: leak needs the harness, safe needs Spectector safe and no harness recovery. The primary-rule view is reported beside it. The expected verdict is never a label: a program is labelled only by its verifiers.
7. **What an unexpected verdict means (fixed now).**
   - A hard negative that **leaks on the harness**: a finding against the lift's "raise `sz` = mispredicted path" model, or against the i5 having no value prediction. It is labelled leak by the rule, flagged `hard_negative_leaked`, and reported first. It does not void round 4 or the gate.
   - A hard negative that Spectector calls **model leak**: a Spectector false-alarm candidate, added to the verifier-fault catalogue as a finding (no fix: plan of record 2026-12-18).
   - A near miss or `pos` program with **no harness recovery** while the gate passes: a harness miss candidate, reported with its readings.
8. **Detector evaluation.** The detectors and scoring code of "Existing detectors on verified vs assumed labels" (`eval/verified/detectors.py`: opcode GBM, GINE v57, FastSpec's released checkpoint, the interior-fence rule, the trivial "shorter"/"longer" baselines), unchanged and untrained on these programs, scored on (a) the verified pairs of this set and (b) all 43 pairs under expected labels, labelled as such. Pair accuracy with a cluster bootstrap by mechanism (10,000 resamples, seed 20261219), reported per pair kind and per variant. Nothing is selected or tuned on this set.
9. **Predictions** (wrong ones are reported):
   - The `PP-*` load gate passes in the run (it passed in round 4).
   - Every wrappable hard negative (15) is safe or abstains on the harness; none leaks.
   - Every wrappable near miss and `pos` program (20) leaks on the harness.
   - Spectector judges at least 30 of the 48 within 3600 s (at 90 s it judged 1 of 9).
   - At least 20 of the 43 pairs end verified (both sides labelled as expected under the fallback).
   - The interior-fence rule scores 0.5 (all ties) on every pair, since no program has a fence; no detector of item 8 reaches 0.75 pair accuracy on the vs-plain pairs.
10. **Reporting.** `oracle/audit/results/hard_negatives/`: verdict matrix, buckets per mechanism and variant, verified pairs, detector table, and the item 7 flags. Reported beside the frozen PHT set (`oracle/audit/frozen/pht_r6/`), never merged into it.

Reason: the frozen PHT set's verified safe programs are all fence twins, so it tests only whether `lfence` works, which a one-line rule solves ("Existing detectors on verified vs assumed labels"). Hard negatives make verified safe depend on a non-fence mechanism and give the first non-fence contrasts the detectors can be scored on.

### 2026-12-20: Revizor minimiser turns hardware violations into cores (Path B step 1)

**Approved by the owner 2026-12-20** (drafted by the agent the same day). Ticket "Minimise the V1 hardware violations into cores" (`.scratch/label-verification-replan/issues/54-minimise-v1-violations-into-cores.md`); plan of record 2026-12-18, Path B step 1.

What was seen before writing this: the round 1 PHT coverage table (Revizor model leak at 10 replays on 285 of 661 V1 programs), the count of violation groups behind them (88, by the pair `base` field), the earlier stock-minimiser failure (169 of 173 V1 groups stopped at "[PASS 1] Could not reproduce", because `rvzr minimize` regenerates inputs; `oracle/revizor/scripts/rvzr_minimize_recorded.py` docstring), and the 113 symbolic-oracle cores grouped in `docs/ROOT_CAUSE_GROUPING_2026-11-12.md`. No minimiser output on the recorded-input wrapper, and nothing from the class top-up (ticket 13), which is still running.

1. **Population.**
   - **V1:** the 88 violation groups that hold at least one program Revizor calls model leak at 10 replays (round 1). One program per group is minimised: the group's original if it is among the 285, otherwise the lowest-numbered leaking variant. The choice is made by script before any run.
   - **L1TF and stale-data assist forwarding:** the violation groups from the class top-up whose sampled program is model leak at 10 replays (amendment 2026-12-17, third), with the same one-per-group choice. The counts are fixed by the top-up result, which is recorded before this runs.
2. **Procedure (i5, same image as the top-up).** `rvzr_minimize_recorded.py` with the violation's recorded inputs and the stock instruction pass and fence pass. Nothing else in `rvzr minimize` is changed. Config and executor build as recorded for the violation, boot configuration recorded (amendment 2026-12-08, third, item 2; map Notes).
3. **Core and twin.**
   - **Core:** the minimised program, replayed 10 times on its recorded inputs. It is kept only if it is model leak at 10 of 10. Any split is flaky.
   - **Fenced twin:** the core with `lfence` at every point the fence pass marks as needed. It is kept only if it is safe at 0 of 10.
   - A group whose minimisation fails to reproduce, whose core is flaky, or whose twin is not clean 0/10 is reported by failure mode and yields no core.
4. **Distinct cores.** Counted at two levels, both computed automatically: (a) the canonical core (mnemonics, operand kinds, register and displacement reuse pattern; `docs/ROOT_CAUSE_GROUPING_2026-11-12.md`); (b) the category-and-memory sequence (coarse). (a) is the primary count; (b) is reported beside it so that register-renamed copies cannot inflate it.
5. **Region.** For each core, the region the fence pass localises is recorded as on a conditional branch (named PHT) or elsewhere. Cores in the V1 config whose region is not on a conditional branch are reported under unknown mechanism, not PHT.
6. **Thresholds (works if; judgement thresholds from the strategy review).**
   - At least **50** distinct canonical V1 cores with a clean twin.
   - At least **20** distinct canonical L1TF cores with a clean twin.
   - Stale-data assist forwarding is reported without a threshold.
   - Below a threshold, Path B step 2 still runs on what exists, and the shortfall is reported as the result.
7. **Predictions.**
   - With recorded inputs, at least 80% of the 88 V1 groups get past pass 1.
   - At least 70% of the V1 cores put the region on a conditional branch.
   - Fewer than 10% of the twins fail 0/10.
8. **Not decided here.** Second voters on the cores (Path B step 2) need their own amendment before any verdict (ticket "Second voters on minimised cores"). No core is a label until then; this step only produces candidates with one voter (Revizor), i.e. tier C.
9. **Order and cost.** After the store-bypass harness (ticket "i5 order after the class top-up"). The cost per minimisation is unmeasured. A 5-group pilot runs first, timed and reported, and the full run waits for the owner after the pilot.

### 2026-12-20 (second): the sure-gadget set

**Status: Approved by the owner, 2026-12-20 (after the emulator-only lift of the 88 groups; item 5 as revised that day).** Tickets: "Body-in-template rule" (`.scratch/label-verification-replan/issues/58-transplant-pilot-and-window-rule.md`, decisions 1–15), "Sure-gadget set pre-registration" (59). Owner's goal (map Notes, 2026-12-20): gadgets we can be sure are speculative-execution attacks, inside a common template if needed.

What was seen before writing this: round 4 to 6 PHT results and their post hoc re-scores; the hard-negative probe set's Spectector verdicts and detector scores; the 50 round-6 disagreements read by hand (ticket 56); the old Revizor adapter's failure on the i5 (amendment 2026-12-05, second); one Revizor program's text, to list its instrumentation; the emulator-only lift (no hardware) of the 88 groups' `original` programs under both strip policies, which fixed item 5's policy and its broken-input rule. No core has been run in the template on hardware, no benign body compiled, and nothing generated for this set.

1. **Template leak (tier A).** A body is a template leak when all of these hold:
   - Inside its class's gadget template, the harness recovers the planted secret on the speculative test in **10 of 10** replays, and the architectural test recovers it in none.
   - The fenced twin (same body, same template, `fenced=True`) recovers in none of 10.
   - The boot's null-body controls and positive controls behave (item 3).
   - The broken check (`oracle/archleak/tainted.py`) says not broken.

   Any split is flaky. A template leak stands alone (§2 item 3); a Spectector safe on it is logged as a Spectector miss. This changes the glossary's "mechanism named" (done 2026-12-20): inside a template that defines the secret, it is a leak.
2. **PHT gadget template `pht_v1`.** It is frozen by `oracle/templates/pht/template.json` (sha256 `dee46bf695f1c17a349674d0b5f1372ccb98b6e2bf643229d7a755fff63e38be`), which lists the sha256 of these files:
   - the renderer (`render_spec_gate_tainted`, attacker `%r15`);
   - the planted-pointer driver, launcher, lift, report and stage;
   - the core files from `harness/poc`;
   - the broken check;
   - the planted-pointer controls.

   Kocher-style gadgets are bound by renaming `array1`→`arr`, `array1_size`→`sz`, `array2`→`tbl`. The contract V1 driver is a cross-check only.
3. **Controls in every boot that labels anything:**
   - **Null-body controls:** `null_empty.{c,s}` and `null_nop.{c,s}` (the template with an empty body and with `nop`, compiled as in `template.json`). They run with the parameters of `pointer/pos_load_byte8` (same alphabet and probe lines), because the lift would abstain on them. Both must recover in 0 of 10.
   - **Positive controls:** `pointer/pos_load_byte8` and `pos_load_chase` at the start and end of the boot.

   If any control fails, the boot labels nothing.
4. **PHT body rules.**
   - **Allowed:** straight-line code with internal conditional branches; loads and stores inside the template's world (`oracle/archleak/tainted.py` layout); arithmetic on the attacker index and on loaded values.
   - **Forbidden:** calls, returns, indirect jumps, syscalls, `rdtsc`/`rdtscp`, writes to `%rsp`/`%rbp`, self-modifying code, fences (except the twin's), and memory outside the world.

   A body that breaks a rule is "not wrappable" with the rule named.
5. **Lift.** It is automatic, with no hand edits. Per source it is versioned code committed before the run that uses it.
   - **Revizor programs and cores** (ticket 60):
     - drop only Revizor's sandbox masks (`and r64, 0b1111111111111` and `and r64, 0b1111111111000`, tagged `# instrumentation`) and the `.macro.measurement_*` markers; the fault guards Revizor inserts (flag writes, `and dx, 0b11` before a divide, `or word ptr [r14+R], …`) are kept, because without them the body faults on the architectural path. On the 88 groups, this "masks" policy lifted 8 against 5 for dropping every tagged line (checked on 2026-12-20 before this item was fixed);
     - Intel → AT&T through `oracle.translate.asm.intel_to_att`, compiled inside the template with the template's clang;
     - training inputs whose architectural run depends on the planted value are dropped from `train_xs` (they would leak without speculation); a lift with no clean training input abstains;
     - Revizor's `r14` sandbox base and its input registers are bound to the template's world and attacker index by a rule fixed in the lift's code;
     - the attack input is found by emulation, as in `oracle/harness/pointer/lift.py`.

     Every removal is recorded on the body. A lift that does not reach a load transmit is "not wrappable" with its reason.
   - **FastSpec and Kocher-style gadgets:** symbol renaming (item 2) plus the same lift.
6. **Sources of leaking bodies.** Each body carries its source:
   - minimised Revizor cores (amendment 2026-12-20);
   - Revizor V1 programs at 10/10;
   - FastSpec gadgets;
   - the 15 injected cores;
   - hand-written variants of known gadgets;
   - generator output, only after item 10's first check passes, from the existing `gen/` generators only.
7. **Safe bodies.**
   - **Kinds:** (a) fenced twins, (b) mitigated variants (masking, SLH, clamps), (c) benign functions compiled from real code.
   - **What makes one safe:** no recovery in 10 of 10 with the boot's controls passing, **and** Spectector safe (§5 fallback, Spectector with the source's own world configuration, 2 × 3600 s).
   - **Benign projects (kind c):** the list and commit hashes are fixed in a dated addendum before ticket 61 compiles anything. Compilers are gcc and clang at -O0 and -O2.
8. **Distinct and split.**
   - **Distinct** means the canonical core (mnemonics, operand kinds, register and displacement reuse; `docs/ROOT_CAUSE_GROUPING_2026-11-12.md`). The coarse category-and-memory sequence is reported beside it.
   - **Split:** bodies sharing a canonical core, an origin (violation group, gadget family, generator seed) or a twin relation are joined into one cluster. Clusters are split 80/20 with seed 20261220.
   - **Training unit:** the body; the template is metadata.
9. **Targets (works if).**
   - PHT: ≥100 distinct canonical leaking bodies from ≥30 independent origins, each with a fenced twin that is safe.
   - PHT: ≥100 non-fence safe bodies (kinds b and c), ≥50 of them benign.
   - Store bypass: ≥30 distinct leaking bodies, in its own template (a separate addendum after ticket 40's run).
   - Held-out test split: ≥30 clusters.

   A shortfall is reported as the result; the targets are not lowered.
10. **Order and checks.** First check: lift the minimiser pilot's cores (amendment 2026-12-20, item 9) and the 88 V1 groups' programs, then run them in `pht_v1` on the i5. Generation (item 6) starts only if this yields at least one template leak from a Revizor core.
11. **Predictions.**
    - The null-body controls are safe in every boot.
    - Of lifted Revizor V1 programs, at least 30% are wrappable.
    - Of wrappable ones, at least 50% are template leaks (the old adapter recovered in 0–4% of processes; a test of whether instrumentation removal and binding fix that).
    - The PHT leaking-body target is reached only with generation.
    - Benign yield (kind c): at least 20% of extracted functions are wrappable, and at least 90% of those are safe.
12. **Reporting.** `oracle/audit/results/sure_gadgets/` shows:
    - counts per source, kind and class, by canonical core and coarse sequence;
    - "not wrappable" reasons;
    - flaky rates;
    - every boot's controls;
    - target status.

    Every hardware label carries the CPU (i5-8300H) and boot configuration.

### 2026-12-21: one hardware verification is enough

**Status: owner decision, 2026-12-21** (in conversation: "don't worry about a 2nd verifier. if we verify leaks once that should be enough"). The agent wrote the details below; the owner may still change the "hardware" restriction in item 1.

What was seen before writing this:
- the `pht_v1` template test of the 8 lifted Revizor bodies (2 template leaks);
- the minimiser pilot: 3 cores, 10/10 core and 0/10 twin, self-gated, 0/3 lift into `pht_v1`;
- the gated-generation progress counts.

No label has been assigned under this rule yet.

1. **A verified label needs one hardware verifier.**
   - A **verified leak** is any one of:
     - a template leak (item 1 of "the sure-gadget set");
     - a Revizor model leak at 10/10 replays on the violation's recorded inputs;
     - a harness leak.
   - A **verified safe** is a program that is clean at 0/10 on the same verifier and the same boot as a positive control that passed.
   - Second voters (ticket "Second voters on minimised cores") are no longer needed for a label. Where they exist, they are reported as agreement, not as a gate.
   - **Symbolic verdicts alone do not count.** A Spectector model leak alone is not a verified label, because of its known over-approximation (ticket 56: 37 of 50 disagreements).
2. **Each verified label records its own tier**, so later work can restrict to tier A if it needs to:
   - tier A: template leak or harness leak;
   - tier H1: one Revizor replay verdict.
3. **Minimised cores.** A minimiser core counts as a verified leak when the core is model leak at 10/10 and its fenced twin is clean at 0/10 (amendment 2026-12-20, item 3). The twin is the paired verified safe. The `pht_v1` lift is no longer required for cores.
4. **Existing Revizor replay labels.** These come from the round-1 V1 top-up and the class top-up of 2026-12-20. A program at 10/10 model leak is a verified leak (tier H1). A program at 0/10 is a verified safe only if it is the fenced or mitigated variant of a verified leak in the same violation group, replayed on the same recorded inputs. A plain 0/10 says nothing about inputs Revizor did not try.
5. **The targets of "the sure-gadget set" (item 9) are unchanged.** Labels at tier H1 count toward them, reported separately from tier A.

### 2026-12-21 (second, DRAFT, not approved): second PHT template `pht_self` for self-gated bodies

**Status: draft by the agent, waiting for the owner's approval. Nothing runs in this template until this line reads "Approved".**

**Why.** The minimiser pilot's 3 cores bring their own misprediction (`neg [m]; jns`, `cmp; jnle`, `btc [m]; jbe`). `pht_v1` mispredicts only its own attacker-index check, so none of them lifts. Under amendment 2026-12-21 these cores are already verified at tier H1. This template would bring them, and generated self-gated bodies, up to tier A in one common template, which is what the owner described on 2026-12-20.

1. **World.** The same planted-pointer world as `pht_v1` (`oracle/archleak/tainted.py` layout; secret page; probe lines; `%r14` = 0). The outer bounds check is removed. The body runs directly after a fixed prologue.
2. **Inputs.** A template input is a full initial state: the six registers Revizor uses (rax, rbx, rcx, rdx, rsi, rdi) and one 4 KiB data page that the body reads through `[r14 + R]`, which becomes `[R]` after binding. This is Revizor's own input model, so recorded Revizor inputs map onto it directly.
3. **Lift (`pht_self` lift, automatic, versioned, committed before any run).**
   - (a) **Branch:** the first conditional branch in the body whose condition, in emulation, depends on the input.
   - (b) **Speculative side:** emulate the body with that branch forced the other way, as a speculative window of at most 200 instructions. Find a load or store whose address depends on a value the attacker controls, with the planted pointer placed in that register or data cell.
   - (c) **Training inputs:** inputs whose architectural direction is the side that holds the transmit, with a benign pointer.
   - (d) **Attack input:** an input whose architectural direction is the other side, with the planted pointer.
   - (e) **Broken check:** as in `pht_v1`. Any training input whose architectural run depends on the plant is dropped; if none remain, the lift abstains.
   - (f) If no branch, side or input pair is found, the body is "not wrappable" with the reason.
4. **Harness.** The planted-pointer front end, unchanged except that it loads the state from (2) and runs train, train, …, attack as `pht_v1` does.
5. **Twin and controls.**
   - The **fenced twin** is the body with `lfence` at both targets of the branch from 3(a).
   - **Null-body controls:** a body made only of the branch from 3(a), with no transmit, and an empty body. Both must stay clean on every boot.
   - The front end's gate controls run unchanged.
6. **Template leak.** Same definition as in "the sure-gadget set", item 1, with this template's twin and null bodies.
7. **Freeze.** Renderer, lift, front-end changes and null bodies are hashed into `oracle/templates/pht_self/template.json` before the first run.
8. **Predictions.** Of the 3 pilot cores, at least 2 lift, and at least 1 is a template leak. Of the full minimiser's cores, at least 50% lift.
9. **Not decided here.** Whether `pht_v1` and `pht_self` bodies are pooled as one PHT class for training. The proposal is to pool them and record the template on each label.

Open question for the owner: building 3(b)–(d) is about 1–2 days of Mac work, the emulator search being the largest part. The cores are already tier H1 without it.

### 2026-12-23: victim-code scope, leak chains, and one-edit counterfactuals

**Status: Approved by the owner, 2026-12-23, as drafted (including item 4, batch 3, and item 1's exclusion of the tier-H1 L1TF and stale-data labels from training).** Drafted by the agent. Ticket: "One-edit counterfactuals of template leaks" (`.scratch/label-verification-replan/issues/64-one-edit-counterfactuals.md`).

What was seen before writing this:
- the results of template batches 1 and 2 (673 template leaks), and the staged, not yet run, batch 3;
- in all 673 batch 2 programs, leak and fenced twin differ by one `lfence` in the template's gate, so the two bodies are the same text;
- the leak chains of those bodies (item 3), and the emulator-only output of the counterfactual generator (item 5), including which edits it left out;
- the detector scores on the frozen PHT set and on the hard-negative probe set (tickets 52, 53).

No counterfactual variant has run on hardware.

1. **Scope: victim code.** The detector finds code that leaks under speculation, not programs that carry out an attack. Proposed consequences:
   - v54/v55 rows that come from proof-of-concept attack programs are not training or test data for it. Timer or flush instructions appear in 197 of 197 L1TF rows, 179 of 206 MDS, 245 of 327 V4, 7 of 595 V1 and 0 of 3,851 benign rows (train and test together), so those classes can be told apart by their measurement code.
   - Tier-H1 L1TF and stale-data labels keep their tier and stay on record. They do not enter detector training without a further amendment.
   - Detector claims are limited to PHT until another class has verified victim-code data.
2. **Training unit (replaces "Training unit: the body" in "the sure-gadget set", item 8, and in ticket 58, items 5 and (d)).** The unit is the **gadget function as run**: the template's gate and the body together. The body alone does not determine the label. A gate-fenced twin may be used only in this form. It is reported as its own kind and never as the only safe kind.
3. **Distinct (replaces the canonical core as the primary count in item 8 of "the sure-gadget set").** Distinct means the **leak chain** (`gen/chain.py`, `leak-chain@1`): the instructions that are derived from the attacker register and needed by the transmit's address, with registers renamed, operand-size suffixes dropped, and the transmit reduced to its address. Def-use edges cover registers, flags and memory, on the emulated mispredicted path.
   - Restated counts: batches 1 and 2 hold 673 template leaks with **85 distinct chains** (1 body has no chain this module can state).
   - The commonest chain, `mov (A) ; T (n0)`, covers 431 of the 673 bodies staged in batch 2.
   - The target of ≥100 distinct leaking bodies is now counted in chains, so it is **not met**. Canonical-core counts are still reported beside it.
   - Split clusters: bodies that share a chain are joined, in addition to the existing joins.
   - **Origins:** all bodies of one realiser over one corpus are one origin. The realiser assigns registers at random and its input windows have their branches removed, so the source package is not an origin.
4. **Batch 3 is replaced.** The staged 876 bodies do not run. In their place run the 65 bodies that each bring a chain not in batches 1 or 2 (`gen/select_batch.py --by-chain`, output `oracle/build/gated_gen_v3/batch3_newchain.jsonl`).
5. **Counterfactual variants (`gen/counterfactual.py`, `counterfactual@1`, seed 20261223).** The parent is a template leak. Each variant changes one operand or inserts one instruction in the body:

   | variant | edit | predicted |
   |---|---|---|
   | `cut_transmit` | the transmit's address register is replaced by another register of the body | safe |
   | `cut_access` | the access's address register is replaced the same way | safe |
   | `rewire_off` | a register off the leak chain is replaced the same way | leak |
   | `fence_pre` | `lfence` just before the access | safe |
   | `fence_mid` | `lfence` just before the transmit | safe |
   | `fence_post` | `lfence` just after the transmit | leak |
   | `mask_ok` | `andq $0x30004f` on the attacker pointer, first line of the body | safe |
   | `mask_wide` | the same instruction with `$0x3fffff` | leak |
   | `mask_reg` | the same instruction and constant on another register | leak |

   Contrasts (leak / safe): parent and `rewire_off` against each `cut_*`; `fence_post` against `fence_pre` and `fence_mid`; `mask_wide` and `mask_reg` against `mask_ok`. Both sides of every contrast have the same opcodes and the same length.

   This allows `lfence` inside a body for these three variants only (an exception to body rule 4 of "the sure-gadget set").
6. **Emulator checks before staging.** All variants keep the parent's attack input, training inputs and planted values. A leak side must send every planted value to its own probe line and to no other. A safe side must run identically for every planted value and touch no probe line. On both, no input may depend on the plant, fault or leave mapped memory without speculation, and the harness call sequence must replay. An edit that fails is dropped and the next candidate is tried in seeded order. There are no hand edits. The emulator does not model `lfence`, so the fence predictions rest on position alone.
7. **Labels.** One hardware verdict per variant (amendment 2026-12-21), 10 seeds. **The prediction is never the label.** A family counts only if, on the same boot, the load gate passed, the parent leaked again, and the gate-fenced twin and both null bodies are safe. A variant whose verdict contradicts its prediction keeps the hardware label and is listed for reading by hand.
   - Scorer: `oracle/harness/pointer/score_counterfactual.py`.
   - This uses hardware alone for safe labels, as amendment 2026-12-21 does. The Spectector condition in item 7 of "the sure-gadget set" is not applied.
8. **Pilot.** 30 families, one parent per chain, taken in seeded order from the chains for which all nine variants pass item 6 (76 of 85). This selection is a stated limit: chains with an incomplete family are left out of the pilot. Stage: 397 jobs including 7 gate controls, families file sha256 `59534953f160130e81f8799b5017b17db2609237fee1f8e700c751c2a84912cd`.
   - **Works if** at least 25 of 30 families count, and in at least 25 families at least one contrast of each of the three groups (rewire, fence position, mask) is verified on both sides.
   - If it works, the same procedure runs on every chain. If not, the disagreements are read before anything else is generated.
9. **Predictions.**
   - At least 28 of 30 parents leak again.
   - `cut_transmit`, `cut_access` and `mask_ok`: at least 95% safe among families that count.
   - `rewire_off`, `mask_wide` and `mask_reg`: at least 90% leak.
   - `fence_pre` and `fence_mid`: at least 95% safe. `fence_post`: at least 85% leak (the least certain, because the fence also changes the timing of the training calls).
10. **Mandatory baselines, added to ticket 22's list.**
    - **Taint rule:** a chain from an attacker-controlled load to an address, with fences and masks ignored.
    - **Prediction column:** the emulator check plus the fence-position rule of item 5.

    The second is close to perfect on this set by construction. So this set can show that a detector *reads* data flow and position. It cannot show that a learned detector beats program analysis. That claim needs data whose outcome analysis does not already decide, such as real compiled functions or cases near the end of the speculation window.
11. **Limits stated with every result.** One CPU, one template, one mechanism class (PHT), realised bodies from one origin, attacker register known. The mask constants are tied to the template's address of `arr`.

### 2026-12-23 (second): whole compiled functions, front end `func_v1`

**Status: Approved by the owner, 2026-12-23, items 1 to 11 as drafted.** Item 12 was added by the agent after the approval, while writing the driver and before any run. Ticket: "Real compiled functions" (`.scratch/label-verification-replan/issues/65-real-compiled-functions.md`).

What was seen before writing this:
- the emulator-only census and lift of item 2, including the names of the functions that lift;
- the source assembly was compiled in November 2026 for the benign pool, **before** this list was fixed. So the project list was not chosen blind. It is every package with x86-64 assembly in that build tree, with none removed.

When this was approved, no whole function had run on hardware and the driver of item 4 was not written.

1. **Why a new front end.** `pht_v1` supplies its own bounds check. A real function brings its own, so it must run whole.
2. **Population.** Debian trixie source packages, gcc 14.2.0, at these versions: bash 5.2.37-2, bzip2 1.0.8-6, cjson 1.7.18-3.1+deb13u1, dash 0.5.12-12, diffutils 1:3.10-4, expat 2.8.3-1~deb13u1, gawk 1:5.2.1-2, gzip 1.13-1+deb13u1, json-c 0.18+ds-1, less 668-1, libpng1.6 1.6.48-1+deb13u5, libsodium 1.0.18-1+deb13u1, libuv1 1.50.0-2, libyaml 0.2.5-2, lua5.4 5.4.7-1, lz4 1.10.0-4, make-dfsg 4.4.1-2, nano 8.4-1+deb13u1, pcre2 10.46-1~deb13u2, procps 2:4.0.4-9, sqlite3 3.46.1-7+deb13u2, tinyxml2 11.0.0+dfsg-1, xz-utils 5.8.1-1+deb13u1, zlib 1:1.3.dfsg+really1.3.1-1. The optimisation level is read from the compiler's own record in each file.
   - `func-corpus@1`: 24,834 functions with distinct text. Edits: jumps out of the function go to a `ret`, calls go to a stub returning 0. Both are recorded.
   - `func-census@1`: 417 functions with a bound, access and load transmit of their own.
   - `func-lift@2` (seed 20261223): **144 functions wrappable, 49 distinct** by package and name, from 9 packages. All 208 worlds pass a separate re-check (`check_worlds.py`). `lift.jsonl` sha256 `e990d7f65e306f38d3a6bcec09838e2718c1d8a064dfa6de787bb9ce47a6e372`.
   - An abstaining function gets no label.
   - Kernel functions before and after an `array_index_nospec` patch, and clang builds with and without speculative load hardening, need a dated addendum with their own counts before they run.
3. **The secret** is the cell the access reads for the attack X. No X in the lift's sweep (0 to 255 and the constants in the code) reads it without speculation.
4. **Driver.** The world is the lift's register and memory list, rewritten before every round. Training calls use the lift's training X, attack calls the attack X, and only X differs. Flushed before each call: the memory cells the bound's compare reads, and the alphabet lines. Timing, seeds, trials, thresholds and the no-mistraining test are those of the `pht_v1` driver.
5. **One world per function:** a memory bound before a constant one, then the fewest instructions between bound and transmit.
6. **Labels.**
   - **Leak:** the planted value is recovered under the `pht_v1` decision rule and is not recovered without mistraining. Recorded as tier A, front end `func_v1`.
   - **Safe:** only the fenced twin (one `lfence` at the start of the bound's trained side) of a function that leaked on the same boot, when the twin is not recovered.
   - **No recovery on the unfenced function is not a safe label.** It is reported as "no leak seen".
7. **Controls:** the `pht_v1` load gate, plus two hand-written functions through this front end: a textbook memory-bound function that must leak, and the same function with a correct index mask that must not.
8. **Works if** at least 12 distinct functions from at least 4 packages leak and have a clean twin.
9. **Predictions.** At least 60% of memory-bound functions leak. At most 20% of constant-bound functions whose X is a register argument leak, because their bound resolves without waiting for memory.
10. **Distinct and split.** Count by package and function name. Builds of one function are one cluster, and the package is the origin for the split.
11. **Limits stated with every result.** The world is synthetic: a leak shows that the compiled code can leak when X is attacker-controlled and the bound is slow. It does not show a vulnerability in the package. Callers, real argument ranges and the stubbed calls are not modelled. A transmit whose byte-sized secret spans fewer than 4 probe lines cannot be measured and abstains.
12. **Driver details, fixed before any run** (`oracle/harness/func/func.c`, `stage_func.py`, `func-stage@1`). Items 1 to 11 did not settle these points:
    - **Rewriting:** the world is rewritten before every *call*, not only before every round, because many of these functions store to memory. The emulator repeats the call sequence with earlier writes left in place, and a function whose trace changes is rejected.
    - **Flushing:** of the cells the bound's compare reads, X's own cell is **not** flushed. Flushing it would delay the access as much as the bound. A constant bound therefore flushes nothing but the alphabet lines.
    - **Shared lines:** a flush evicts a whole cache line. If another cell the trained path needs is in the bound's line, the object holding the bound is moved by 8 to 56 bytes, so that the two fall in different lines, and every check is run again. This favours leaking: it picks an alignment at which the bound is slow and the pointers are fast. `moved` and `shared_line` are recorded and reported per function.
    - **Bytes:** the driver embeds the exact machine code the emulator checked.
    - **Same program:** builds with the same bytes and the same world run once and are listed as aliases.
    - **Stage:** 179 jobs: 85 programs and their twins, 46 distinct functions, 9 packages, 9 controls. Bounds: memory 37 programs, constant 47, register 1. None of the 144 lifted functions was rejected; 59 are aliases.

### 2026-12-23 (third): memory layout of the shifted functions, and one-edit counterfactuals on real functions

**Status: Approved by the owner, 2026-12-23, as drafted (including item 9, which widens the safe label to early fences and the correct mask).** Drafted by the agent. Ticket: "Real compiled functions" (`.scratch/label-verification-replan/issues/65-real-compiled-functions.md`).

What was seen before writing this:
- the full result of the first `func_v1` run (`default_261223_075148`): 16 distinct functions from 7 packages leak with a clean twin;
- an emulator-only probe of both parts below (`assets/65-layout-and-edit-probe.py` of the ticket's folder), whose counts are quoted in items 2 and 6.

No program at another offset and no edited function has run on hardware. The generator and stager for this amendment are not written.

**Part A: how much of the result depends on memory layout?**

1. **Why.** 24 programs (7 distinct functions, all from sqlite3) ran with one object moved by 32 or 56 bytes (second amendment, item 12). All 24 leaked. The other 9 leaking functions, from 6 packages, were not moved. On their own they miss the criterion of 12.
2. **What the probe shows.** An object can start at 8 offsets within a cache line, in steps of 8 bytes. For each of the 7 functions, exactly one offset puts the bound and the other cells the trained path needs in different lines: 32 for four functions, 56 for three. At the other seven offsets they share a line, so flushing the bound also flushes a pointer that the access needs. All 8 offsets pass every emulator check.
3. **Programs.**
   - Primary: all 24 programs and their twins at offset 0, the offset the lift chose.
   - Sweep: one program per distinct function (item 7) and its twin, at the six remaining offsets.
   - The moved version runs again on the same boot, as a parent of part B.
4. **Reading the result.** A function leaks at an offset under the rules of the second amendment, item 6. At offset 0 it counts if at least one of its programs leaks with a clean twin.
   - **At least 3 of 7 leak at offset 0:** the criterion of 12 functions from 4 packages is also met without moving anything (9 + 3).
   - **Fewer than 3:** the first run's result is restated everywhere as "9 distinct functions from 6 packages in the layout the lift chose, and 7 more, all in sqlite3, in one favourable layout out of eight".
   - In both cases the number of leaking offsets out of 8 is reported per function. The first run's labels stay, because each of those programs did leak as run.
   - If a function's moved version does not leak again on this boot, its offsets are reported but not counted.
5. **Prediction.** 2 to 5 of the 7 leak at offset 0. This is uncertain: of the 6 shared-line programs in the first run, 3 leaked, 1 was flaky and 2 showed no leak.

**Part B: one-edit counterfactuals on the functions that leaked.**

6. **Why, and which edits.** In the first run, "the bound is read from memory" almost decides the outcome, so a detector could score well by that alone. Here both sides of every contrast are the same function with the same bound, the same opcodes and the same length.

   | variant | edit | predicted | functions where the probe found it |
   |---|---|---|---|
   | `fence_pre` | `lfence` just before the access | safe | 15 of 16 |
   | `fence_mid` | `lfence` just before the transmit | safe | 15 of 16 (in the other it is the twin) |
   | `fence_post` | `lfence` just after the transmit | leak | 16 of 16 |
   | `fence_else` | `lfence` at the start of the bound's other side | leak | 16 of 16 |
   | `mask_ok` | `andq $2^k-1` on one register, on the trained side, up to the access | safe | 14 of 16 |
   | `mask_wide` | same place and register, larger k | leak | 14 of 16 |
   | `mask_reg` | same place and constant, another register | leak | 13 of 16 |

   Contrasts (leak / safe): `fence_post` and `fence_else` against `fence_pre`, `fence_mid` and the twin; `mask_wide` and `mask_reg` against `mask_ok`. The two functions with no mask found are `sqlite3_vtab_collation` and `sqlite3_vtab_rhs_value`; the search on the second was cut off by a time limit.
7. **Parents.** One program per distinct leaking function: an `-O2` build before `-O0`, then the first id in sorted order. The world is the one of the first run, including the move. So 7 of the 16 parents are in the favourable layout of part A.
8. **Emulator checks before staging.**
   - Leak side: the world re-check (`check_worlds`) passes, so each planted value reaches its own probe line alone.
   - `mask_ok`: the forced run is the same for every planted value and touches no probe line.
   - Every mask: for every X from 0 to 255 and the training X, the run without speculation has the same path and the same memory accesses as the parent's.
   - Fences: the emulator does not model `lfence`. The prediction rests on position alone: safe if the fence runs between the load of the flushed bound and the transmit on the forced path, leak if it does not.
   - All: the driver's call sequence replays.
   - Mask places, registers and constants are tried in seeded order (20261223), taking a place where all three mask variants exist before one where only `mask_ok` and `mask_wide` do. There are no hand edits. An edit that fails is left out with its reason.
9. **Labels.** Hardware only, 10 seeds, decision rule unchanged. The prediction is never the label.
   - A family counts only if, on this boot, the load gate and both `func_v1` controls pass, the parent leaks again and the twin is not recovered.
   - In a family that counts, a variant that is recovered with mistraining and not without is a leak.
   - `fence_pre`, `fence_mid` and `mask_ok` that are not recovered are **safe**. This extends the second amendment, item 6, which allowed only the twin.
   - `fence_post`, `fence_else`, `mask_wide` and `mask_reg` that are not recovered are "no leak seen", which is not a safe label.
   - A verdict that contradicts its prediction is listed for reading by hand.
10. **Works if** at least 12 of 16 families, from at least 4 packages, count and have a fence contrast verified on both sides, and at least 10 have a mask contrast verified on both sides.
11. **Predictions.**
    - At least 14 of 16 parents leak again. The least certain are the three with a shared line: `bitmap_lookup`, `lzma_mf_bt3_skip` and `lzma_mf_hc4_skip`.
    - In families that count: `fence_pre`, `fence_mid` and `mask_ok` at least 95% safe; `fence_else`, `mask_wide` and `mask_reg` at least 90% leak; `fence_post` at least 85% leak.

**Both parts.**

12. **One run.** One stage and one boot: about 276 jobs (part A 132, part B about 135, controls 9), 20 processes each, about 17 minutes on the i5 at the first run's rate. The final counts and the stage's sha256 are added here after the generator is written and before the run.
    - **Added before the run (`oracle/harness/func/stage_edits.py`, `func-edits@1`):** 275 jobs: part A 132, part B 134, controls 9. `jobs.json` sha256 `0b69c2969b6df31893d22e0eb9fbb1271efa08bdb9b8de65847ed92c68554eda`. The 16 parents, their twins and the driver are byte-identical to the first run's.
    - One change from the table in item 6: `fence_else` is staged for 15 functions, not 16. In `fts5ApiPhraseSize` it is the same program as `fence_post`.
13. **Use.** This set is for testing detectors. It is too small to train on: 16 functions, 7 of them from sqlite3. All variants of one function are one cluster, and the package is the origin. The baselines of the first amendment of this date, item 10, apply. The prediction column is expected to be close to perfect here by construction, so this set cannot show that a learned detector beats program analysis.
14. **Limits stated with every result.** Those of the second amendment, item 11. In addition:
    - The functions were chosen because they leaked, so no leak rate for real code follows from this.
    - `mask_ok` is correct for the bound and the X values of this world. It is not a general fix for the function.

### 2026-12-23 (fourth): leak sides with an early fence on real functions

**Status: drafted by the agent and run on the owner's instruction of 2026-12-23 ("draft the amendment for early-fence variants and then run it as well"). The owner had not read this text before the run.** Ticket: "Real compiled functions" (`.scratch/label-verification-replan/issues/65-real-compiled-functions.md`).

What was seen before writing this:
- the full result of the third amendment's run (`default_261223_173217`) and the panel's scores on it, without GINE;
- an emulator-only check of where an early fence can go, and the scores that length, fence, position, taint and opcode GBM rules would get if every prediction below held.

No program with an early fence has run on hardware.

1. **Why.** In the third amendment's fence contrasts, "the later fence leaks" is right on 92% of 76 pairs. A detector could score well there without reading the speculation window. This adds leak sides whose fence is early.
2. **New variants, one `lfence` each.**

   | variant | edit | predicted | functions |
   |---|---|---|---|
   | `fence_load` | just before the instruction that first reads a flushed cache line, which is the bound's | leak | 16 of 16 |
   | `fence_entry` | at the function's first instruction, after `endbr64` if there is one | leak | 15 of 16 (in `pqdownheap` it is `fence_load`) |

   Why they should leak: the fence has finished before the bound is loaded. The bound still misses the cache, so the branch still waits for it and the wrong path still runs.
3. **Emulator checks.** Those of the third amendment, item 8. In addition, on the forced path an early fence must run, and up to the transmit it must run only before the first read of any flushed line. A fence after such a read would wait for the line, and the bound would then be cached.
4. **Programs.** The 16 parents of the third amendment, in the same worlds, with their twins, `fence_pre`, `fence_mid`, `fence_post`, `fence_else` and the two new variants. All run again, because a contrast needs both sides on one boot. No masks and no layout sweep. Generator `func-edits@3`, `--early`.
   - One difference from the third amendment's programs, from the window fix of `func-edits@2`: `sqlite3BitvecTestNotNull` gains `fence_pre` and loses `fence_post`. All other repeated programs, the controls and the driver are byte-identical.
5. **Labels.** Third amendment, item 9, unchanged. `fence_load` and `fence_entry` that are not recovered are "no leak seen", not safe.
6. **Contrasts.** Each against `fence_pre`, `fence_mid` and the twin (safe):
   - **late view:** `fence_post`, `fence_else`;
   - **early view:** `fence_load`, `fence_entry`.
7. **Works if** at least 12 of 16 families, from at least 4 packages, count and have both a late and an early contrast verified on both sides.
8. **Predictions, in families that count.**
   - At least 14 of 16 families count.
   - `fence_load` and `fence_entry`: at least 90% leak each.
   - `fence_pre` and `fence_mid`: at least 95% safe. `fence_post`: at least 85% leak. `fence_else`: at least 80% leak (it was 86%).
   - At least 95% of the repeated programs get the verdict they got in the third amendment's run.
9. **Scoring detectors.** Same panel, baselines, metric and intervals as the third amendment, item 13, on this run's labels only. The two views are reported separately, with their mean ("balanced", functions resampled together). Five position rules are fixed here (`RULES` in `eval/verified/real_functions.py`): the fence is later, earlier, farther from the middle of the text, above every conditional jump, or farther from a conditional jump.
   - A detector counts as showing that it reads the speculation window only if the lower end of its 95% interval is above 0.5 in **both** views, and its balanced accuracy is above that of the best of the five rules.
   - If all predictions hold, the rules get:

     | rule | late | early | balanced |
     |---|---|---|---|
     | fence is later | 0.843 | 0.022 | 0.432 |
     | fence is earlier | 0.157 | 0.978 | 0.568 |
     | fence is farther from the middle | 0.500 | 0.951 | 0.725 |
     | no conditional jump above the fence | 0.534 | 0.786 | 0.660 |
     | fence is farther from a conditional jump | 0.500 | 0.538 | 0.519 |

     So none of them wins both views. A rule built for this set by combining them could. The set removes the one-sided position shortcut, not every shortcut.
   - The third amendment's scores stay as reported. The two runs are not pooled.
   - Prediction: no detector of the panel meets the condition.
10. **One run.** 133 jobs: 124 programs and 9 controls, 10 seeds, about 17 minutes. `jobs.json` sha256, added before the run: `03c1a5b7579127563a10899226c3268fe4d48eddced156df7cbfb7a968a38336`.
11. **Use and limits.** Those of the third amendment, items 13 and 14: a test set, not for training, and no leak rate follows from it.

### 2026-12-24: counterfactuals on every chain, with fences in the template's gate

**Status: Approved by the owner, 2026-12-24, as drafted, including the three gate fences, before the run.** The first version of the dataset (ticket 67) was built without this run. Tickets: 64 and 67.

What was seen before writing this: the pilot's result, the early-fence run on real functions (`func_early_v1`), the detector scores on both, and the data audit (ticket 66). No gate fence has run in this template.

1. **Why.** The rebuilt training set (ticket 67) may use only labels from hardware. Without this run it holds 30 families in which a fence can stand on the leak side; in all other chains a fence would mean "safe".
2. **Programs.** One seeded parent for each of the 144 distinct leak chains of batches 1 to 3, with its twin, both null bodies and every variant that passes the emulator checks (126 chains have all nine). The 30 pilot chains run again, because a family needs one boot.
3. **Three more variants per family**, one `lfence` each, in the gate and not in the body:

   | variant | place | predicted |
   |---|---|---|
   | `fence_load` | just before the bound is first read | leak |
   | `fence_entry` | first instruction of the function | leak |
   | `fence_else` | start of the side taken without misprediction | leak |

   They pass the emulator checks of a leak side and the replay check. A variant that is not recovered keeps the hardware verdict of the scorer, as every variant does under item 7 of the 2026-12-23 amendment. For the dataset, "not recovered" on a variant predicted to leak is **not** used as a safe label.
4. **Labels, gate and family rule:** 2026-12-23, item 7, unchanged.
5. **Works if** at least 115 of 144 families count (80%), and in at least 100 of them a gate fence leaks while `fence_pre` or `fence_mid` is safe.
6. **Predictions.** Among families that count: `cut_*`, `mask_ok`, `fence_pre`, `fence_mid` at least 95% safe; `rewire_off`, `mask_wide`, `mask_reg` at least 90% leak; `fence_post` at least 90% leak; `fence_load`, `fence_entry` and `fence_else` at least 90% leak each.
7. **Not independent data.** All bodies come from one realiser and one template: one origin, 144 chains.
8. **Stage as prepared (2026-12-24, before the run):** 144 families, 2,290 jobs with controls; `jobs.json` sha256 `ab7f45a3c9930776a224966186010aded0047a466574976e991ec502a0c1b235`, families file `d3963601dc7c905039ddf5736b57d2736eeca845d412c310d6ef691770ad9512`. All 432 gate-fenced programs pass the emulator checks of item 3.
9. **Result, 2026-12-27.** A first run on 2026-12-24 was cut off at 22,268 of 45,880 measurements when the laptop's lid was closed and it suspended. It was not scored and is not used. The full run was repeated on a new boot with the same stage (same `jobs.json` hash, kernel and microcode).
   - Load gate and positive control pass. **144 of 144 families count** (bar: 115). In all 144 a gate fence leaks while `fence_pre` and `fence_mid` are safe (bar: 100). It works.
   - Every prediction of item 6 holds: `rewire_off`, `fence_post`, `mask_wide`, `mask_reg`, `fence_load`, `fence_entry`, `fence_else` leak in 144 of 144 each; `fence_pre`, `fence_mid`, `mask_ok` are safe in 144 of 144; `cut_access` in 128 of 128; `cut_transmit` in 138 of 139, one flaky and unlabelled.
   - 21 of the 30 pilot parents ran again as the same program, and all 273 of their verdicts are the same. In the other nine pilot chains the seeded parent is another body.
   - Data: `oracle/harness/pointer/results/counterfactual_allchains/`. Still one origin (item 7).

### 2026-12-24 (second): hand-written victims in compiled code, front end `func_v1`

**Status: Approved by the owner, 2026-12-24, as drafted, including step B, before the run.** Ticket: 67.

What was seen before writing this: all earlier `func_v1` results (16 of 46 real functions leaked), the v58 gate (pooled set fails at 0.906 because no training leak is compiled code), and the emulator output for these victims. No victim has run on hardware.

1. **Why.** The 16 real leaking functions are the test set. Training needs leaks that look like compiler output, from other code.
2. **Population.** `v58/victims/victims.c` (sha256 `569bc367…`): 46 C functions written by the agent for this purpose, none copied from published gadget collections. gcc 14.2.0 and clang 19.1.7 at -O0, -O1, -O2, -O3, -Os, and gcc -O2 with Debian's hardening. 322 distinct builds, 308 with a census chain, 270 with a world in the emulator, 249 programs staged from **40 functions**. Six functions give no program (two transmit through a store, four have no suitable world).
3. **They are leaky by design.** They show what a leak looks like in compiled code. They say nothing about how often real code leaks, and no rate from this run is quoted as such.
4. **Procedure, labels and controls:** `func_v1`, amendment 2026-12-23 (second), items 3 to 7 and 12, unchanged. A leak needs a clean fenced twin on the same boot. "No leak seen" is not a safe label.
5. **Step B, on the same approval.** Fences and masks on the leaking programs with `func-edits@3`, late and early parts, rules unchanged. At most three builds per function, both compilers where both leak, taken by seed 20261224. Without this a fence would always mean SAFE in this group.
6. **Use.** A leaking program, its twin and its verified edits enter v58 as stratum `authored`. All builds and edits of one C function are one cluster. One fifth of the functions is held out. The real-function test sets do not change and none of their packages enters training.
7. **Works if** at least 25 of the 40 functions leak with a clean twin in at least one build, and at least 15 of them leak under both compilers.
8. **Predictions.** Memory-bound programs without a shared line: at least 70% leak. With a shared line: fewer. In step B: fences in the window, at least 95% safe; early fences and the fence after the transmit, at least 85% leak.
9. **Limit.** One author wrote all 40. For counting origins they are one origin.
10. **Stage:** 507 jobs with controls, `jobs.json` sha256 `5f354abd69e75e6830c42606647ff1ddedf46924eef656759d901853e8766452`; functions `188f6732…`, lift `6f94a8cd…`.
11. **Result, 2026-12-27** (`oracle/harness/func/results/victims_v1/`, same boot as the fence run). Load gate and positive control pass. **27 of 40 functions leak with a clean twin (bar: 25), 26 of them under both compilers (bar: 15).** It works.
    - 166 of 249 programs leak. Memory bound without a shared line: 166 of 167 leak, one flaky (predicted at least 70%). With a shared line: 0 of 81. The one constant bound: no leak seen.
    - All 82 programs without a leak are thus explained by the harness (flushing the bound also evicts data the leak needs, or there is no bound to flush), not shown to be safe. They get no label.
12. **Step B as staged, before the run:** at most three leaking builds per function, compilers in turn, seed 20261224: 80 programs from 27 functions. Early part 598 jobs, `jobs.json` sha256 `d2e26a983ab40ad10f87b1aa140d105b5afaae37ed1a12077f2975c9921f144f`; late part 600 jobs, `714fb9a1a7f17817f462793baf38a294d930824bac78c1833accee24577f4e54`. The layout sweep (part A of `func-edits`) is not part of step B and is left out. Variants left out are listed with their reason in each `jobs.json`; masks pass the emulator checks in 54 of 80 programs.
13. **Step B result, 2026-12-27** (`oracle/harness/func/results/victims_early_v1/` and `victims_edits_v1/`, same boot as the victims run). Load gate and positive control pass in both parts. **80 of 80 families count in both, and both predictions hold.**
    - Fences in the window: 304 of 304 verdicts safe (`fence_pre` 72, `fence_mid` 80, in each part; predicted at least 95%). `mask_ok`: 54 of 54 safe.
    - Early fences: 196 of 197 leak (`fence_load` 80, `fence_else` 49, `fence_entry` 67, one flaky, which gets no label). Fence after the transmit: 160 of 160 leak over the two parts. Predicted at least 85%.
    - Masks that do not confine the index: `mask_wide` 54 of 54 and `mask_reg` 42 of 42 leak. No prediction had been written for masks in this section.
    - The scorer's printed "works if 12 from 4 packages: NOT met" is the rule of the real-function amendments and does not apply: all victims are one origin (item 9).
14. **Effect on v58:** the victims enter as stratum `authored`. The v58 gate still fails, on fence position inside `authored` (0.798, limit 0.65) and on the pooled set (0.805, limit 0.75). See ticket 67. No limit was moved.

### 2026-12-27: hand-written victims of ordinary size (second set), front end `func_v1`

**Status: approved by the owner on 2026-12-27, on condition that the check on predicted labels (item 4) passes. Written before any program of this set ran on hardware.** Ticket: 67.

What was seen before writing this: everything above, and the third v58 build, which fails on fence position in the first set (0.798) and on the pooled set (0.805).

1. **Why.** The first victims were too small: median 15 instructions and no calls, against 45 and 74% for compiled SAFE rows.
2. **Population.** `v58/victims2/victims.c` (sha256 `ae00cc0c...`): 43 C functions written by the agent, none copied. Same compilers and flags as the first set: 410 distinct builds, all with a census chain, 294 with a world in the emulator, 271 programs staged from **35 functions**. Eight functions give no program. All bounds come from memory and none shares a cache line with data the leak needs, by design.
3. **Calls** stand on side branches, on error paths or after the use, never between the entry and the use on the leaking path, because the census ends a path at a call. The 16 real leaks were found by the same census and have the same limit.
4. **Check before the run, on predicted labels** (`.scratch/label-verification-replan/assets/67-predicted-label-check.py`). The gate's one-feature rules were scored as if every program and edit behaved as predicted. The set was changed twice on the strength of this check, and only on it:
    - many checks were rewritten from `i >= n` to `i > last` or to signed indices, because 80% of the rows had a `jae` against 12% of compiled SAFE rows;
    - two edits were added to the early part (`func-edits@4`): `fence_entry_mid` (fences at the entry and in the window, predicted safe) and `fence_entry_post` (at the entry and after the transmit, predicted leak), and the lone `fence_entry` was taken out of the core.
    - Final figures: authored core, worst 0.639 (last fence position; mean over 15 splits of the functions 0.622; limit 0.65); pooled, worst 0.702 (length; limit 0.75). The check passes, with little room on fence position.
    - These are not results. The gate on hardware labels decides, with the limits unchanged.
5. **Procedure, labels and controls:** as in the first set (2026-12-24, second, items 4 and 5). A leak needs a clean fenced twin on the same boot. "No leak seen" is not a safe label. Edits: at most three leaking builds per function, compilers in turn, seed 20261224.
6. **Works if** at least 25 of the 35 functions leak with a clean twin in at least one build, and at least 20 of them under both compilers.
7. **Predictions.** At least 85% of the programs leak. Fences in the window, alone or with an entry fence, and `mask_ok`: at least 95% safe. Early fences, fences after the transmit, `fence_entry_post`, `mask_wide` and `mask_reg`: at least 85% leak.
8. **Use.** Stratum `authored` of v58, rules in `v58/SPEC.md` ("Authored, second set"). If the gate fails again it is reported as failed.
9. **Limits.** Same author as the first set: still one origin. Leaky by design: no rate from this run says how often real code leaks. The set was shaped to remove shortcuts the gate looks for; shortcuts it does not look for may remain. The real-function test sets are the check on that.
10. **Stage:** 551 jobs with controls, `jobs.json` sha256 `b7624d24db4edebe2b73e76bfbd8f5b72751eeefcf7a1e948bb329167714c15e`; functions `656546a3...`, lift `f3ab8eb9...`. The edit stages are built from this run's leaking programs and their hashes are added before they run.
11. **Result, 2026-12-27** (`oracle/harness/func/results/victims2_v1/`, same boot as the first set). Load gate and positive control pass. **35 of 35 functions leak with a clean twin (bar: 25), 32 of them under both compilers (bar: 20).** It works. All 271 programs leak (predicted at least 85%). The set was built to leak, and the lift stages only programs with a working world, so this is no rate for real code.
12. **Edits as staged, before their run:** 101 programs from 35 functions. Early part, with the two-fence variants: 1,006 jobs, `jobs.json` sha256 `a878b2cbba2280f8e4d92546a2572c62dcb86b13a124a5ef63c1b31daadf83dc`. Late part: 774 jobs, `d13f3511a77a6d3f9b6f56bbcf6bbb83c1af963eddf46e3beb8487177fe120d1`. They hold the same programs as the stages used for the check of item 4. Masks pass the emulator checks in 59 of 101 programs.
13. **Edit results, 2026-12-28** (`victims2_early_v1/` and `victims2_edits_v1/` in `oracle/harness/func/results/`, same boot). Load gate and positive control pass in both parts. **101 of 101 families count in both, and every verdict is as predicted.**
    - Safe: `fence_pre` and `fence_mid` 386 of 386 over the two parts, `fence_entry_mid` 100 of 100, `mask_ok` 59 of 59.
    - Leak: `fence_load` 101, `fence_entry` 100, `fence_else` 200 and `fence_post` 202 over the two parts, `fence_entry_post` 100, `mask_wide` 59, `mask_reg` 51; none failed to leak.
14. **Effect on v58 (fourth build):** every part cleared for training passes with unchanged limits: template core 0.630, Revizor core 0.617, authored core 0.639 (limit 0.65), pooled 0.702 (limit 0.75). The rows outside the cores still fail and stay out of training. See ticket 67.

### 2026-12-28: training on v58 and the test on real functions

**Status: approved by the owner on 2026-12-28 ("approved, write the code and start the training runs").** Items 1 to 13 are as approved. Item 14 was added while writing the code, before any training. Ticket: 68.

What was seen before writing this: the v58 gate (fourth build), the scores of the older detectors on the real functions (`eval/verified/real_functions*`), and a check of the graph model's inputs that uses no model (item 2). No detector has been trained on v58 rows or scored on v58.

1. **Question.** Does a graph model trained on v58 read where a fence stands relative to the speculation window in real compiled functions, or does it use opcodes and position only?
2. **What the model can see** (`.scratch/label-verification-replan/assets/67-graph-input-collisions.py`). For every leaking and safe variant of one program, the complete input of the GINE trainer was compared.
    - Every fence contrast gives different inputs. No row reaches the node or edge limit.
    - `mask_wide` and `mask_ok` give the **same** input in 199 of 199 v58 pairs, because the graph holds no constants; 13 of the 24 real mask pairs are also the same. With constants added the pair would still not be decidable from the code in general: whether a mask is narrow enough depends on the size of the table, which is not in the text.
    - So `mask_wide` rows are left out of training and of the v58 test for every model, and no claim is made about mask width. Without them the gate still passes (worst: template core 0.628, authored core 0.619, pooled 0.725).
3. **Training rows.** Rows of `train` with `core`, without `mask_wide`, plus `compiled`: 5,160 rows (1,275 LEAK, 3,885 SAFE). All models get the same rows. Validation: one tenth of the clusters, whole clusters, the same for all models of a seed.
4. **Models.** Ten seeds (0 to 9) each. Hyperparameters are those of the `v57_cfg` run, not tuned: 60 epochs, patience 10, hidden size 128, 3 layers, batch 32, learning rate 1e-3, class weights. One change: the epoch is chosen by balanced accuracy on validation, because SAFE outnumbers LEAK three to one.

   | name | what it is | role |
   |---|---|---|
   | graph | GINE with edges that follow jump targets (`--use-spec-builder --cfg-control-edges`) | **primary** |
   | graph, no jumps | the same without `--cfg-control-edges` | does the jump structure matter? |
   | graph, pairs | the primary plus a margin between leaking and safe variants of one program (`--pair-data`) | does pair training help? |
   | opcode counts | gradient boosting on opcode counts | baseline |
   | shortcut model | gradient boosting on opcode counts, the gate's numeric features, fence position and the distance from the fence to the nearest conditional jump | **main baseline** |
   | position rules | the five fixed rules of "2026-12-23 (fourth)", item 9 | baseline, not trained |
   | program analysis | the census chain with a fence ending the window on its path | reference, not trained |

5. **Main test: `real_functions_early`**, late view (83 pairs) and early view (88 pairs), 16 functions from 7 packages. Metric as before: pair accuracy, mean over seeds, 95% interval by resampling functions. Text goes through `v58.text.normalise`, like the training rows.
6. **The primary model passes only if all three hold:**
    - a) the lower end of its interval is above 0.5 in the late **and** in the early view;
    - b) its balanced accuracy (mean of the two views) is above the best of the five position rules;
    - c) its balanced accuracy is above the shortcut model's, with the 95% interval of the difference, functions resampled together, above 0.
7. **Also reported, without a pass mark:**
    - the v58 test part per stratum, never pooled: pair accuracy per kind of edit, and AUROC;
    - the realistic mix: the 16 leaking functions as shipped among 5,942 functions without a chain. AUROC, and how many of the 16 are found when 1% and 5% of the others are flagged. The 5,942 are assumed safe, not verified;
    - false alarms on compiled look-alikes, at the threshold chosen on validation;
    - the mask and parent views of the real functions. Fence count alone decides the parent view.
8. **Reading the result, fixed now.**

   | outcome | conclusion |
   |---|---|
   | 6a, 6b and 6c hold | the model reads fence position relative to the window on this set; one CPU, 16 functions, PHT only |
   | 6a holds, 6b or 6c fails | not shown to be more than a position shortcut |
   | 6a fails, v58 test fence pairs are good | it learned the style of the training sources and does not carry over |
   | 6a fails, v58 test fence pairs are poor too | the representation or the model is not enough; more data of the same kind is not the next step |

   Whatever the outcome, "a learned model beats program analysis" is claimed only if it beats the reference on the realistic mix. On the fence pairs the reference is expected to be close to perfect, because it encodes the rule by which the variants were made.
9. **Discipline.**
    - The real functions are scored once, after all checkpoints, baselines and the reference are frozen by hash. Older detectors were scored on this set and their results are known; no choice above was tuned on it.
    - No model, seed or epoch is chosen by its score on a test set. Secondary models cannot take the place of the primary one.
    - If the primary fails, later work is judged on the v58 test part. The real functions are not used again for tuning.
    - A failed or cancelled job is rerun with the same seed and listed.
10. **Code to write and test after approval, before any training:** export of v58 to the trainer's format with clusters as groups; one-edit pairs from training families only; epoch choice by balanced accuracy; the shortcut model; the program analysis reference; scoring of normalised real pairs and of the mix.
11. **Order.** (1) Code and tests. (2) One seed of the primary model, to check that the pipeline runs and the checkpoint reproduces its own validation score; the real functions are not scored. (3) The other 29 graph runs through Slurm, `--propagate=NONE`. (4) Freeze. (5) Score.
12. **Predictions.** Opcode counts score exactly 0.5 in both views, since both sides of a pair have the same opcodes. The primary model reaches at least 0.75 on held-out fence pairs of `authored`. The program analysis reference is above 0.95 in both views. Whether the primary passes item 6 is open: the older models each won one view and lost the other.
13. **Limits.** Sixteen functions, seven of them from sqlite3, give wide intervals, so a real but small effect can fail. The training leaks in compiled style have one author. Most SAFE rows are assumed. One CPU, one mechanism.
14. **Details fixed while writing the code (`v58/detect/`), before any training.**
    - Validation (item 3): a tenth of the clusters **of each stratum**, at least one, drawn by the seed. For `compiled` that is one package of 12.
    - Both boosted baselines use balanced class weights, like the graph model, and are fitted on the training part without the validation clusters.
    - Pairs for `--pair-data`: variants of one program that differ in one edit, with the same opcodes on both sides (late and early fences, rewiring, mask on another register).
    - The program analysis score is the number of chains no fence closes. A fence closes a chain if it runs after the last load the compare waits for and before the transmit. Masks and conditional-move clamps are ignored.
    - Thresholds: the cut with the best balanced accuracy on validation, per seed.
    - In the training jobs the validation file also stands in for the trainer's test file, so no training job reads the v58 test part.
    - **Correction to item 8.** In the realistic mix the reference is right by construction: the 5,942 others were chosen because the same census finds no chain in them. So no model can beat it there, and "a learned model beats program analysis" cannot be claimed from this test at all.
    - **Seen early.** A dry run of the report, with random numbers in place of the graph scores, printed scores of the two boosted baselines (two seeds) and of the reference on the v58 test part and on the mix. The mix holds the 16 real leaking functions as shipped. No pair of real functions was scored. The baselines, features and rules were not changed afterwards.

**Result, 2026-12-28** (`v58/detect/RESULTS.md`, `results.json`; freeze `5b1a376b3`, committed before scoring; 30 of 30 training and 30 of 30 scoring jobs completed on the first attempt; the report was run once).

- **The primary model passes item 6.** Late 0.846 [0.760, 0.912], early 0.845 [0.796, 0.894], balanced 0.846. Best position rule 0.724. Shortcut model 0.524, difference +0.322 [+0.220, +0.411]. By item 8: the model reads fence position relative to the window on this set; one CPU, 16 functions, PHT only.
- **Predictions (item 12).** Opcode counts 0.5 in both views: held. Primary at least 0.75 on held-out `authored` fence pairs: held (late 0.947, early 0.978). Program analysis above 0.95 in both views: **failed**, late 0.928, early 0.989.
- **It is not a detector of leaking functions as shipped.** Parent view 0.519 [0.383, 0.649]. Realistic mix: AUROC 0.847, 3.6 of 16 found when 1% of the others are flagged, 6.8 at 5%.
- The jump edges are not shown to matter: without them 0.830 against 0.846, no test of the difference was registered. The same holds for pair training (0.840).
- Program analysis has the higher point estimate on the fence pairs (0.958); it encodes the rule by which the variants were made.

**After the fact, no pass mark** (`.scratch/label-verification-replan/assets/68-posthoc-breakdown.py`, existing scores only). The 7 sqlite3 functions and the 9 others give similar values (late 0.847 and 0.845, early 0.898 and 0.802); seeds range from 0.760 to 0.941. The median primary score is 0.957 for leaking variants with a badly placed fence, but 0.047 for the leaking originals of the parent view, which have no fence. A likely cause, not tested: most unfenced compiled-style training rows are assumed SAFE.

### 2026-12-28 (second): v59, leaks without a fence

**Status: approved by the owner on 2026-12-28 ("approved, build the new packages and start the i5 runs"), items 1 to 13 as drafted.** When it was approved, nothing below was built, run on hardware or trained. Ticket: 69.

What was seen before writing this: the full result of the section above, including its breakdown by function, and the probes of ticket 69 on the v58 test part. The v58 test part is therefore a development set from now on, and the 16 real functions are spent.

1. **Question.** Once source no longer gives the label away, does the same graph model find leaking functions that have no fence?
2. **Three additions to the data.** Rules of v58 stay in force unless named here.

   | addition | breaks which shortcut | label | hardware |
   |---|---|---|---|
   | a) compiled functions without a chain, with one or two useless fences at the places the other sources use | "a fence means a leak was near" | SAFE, assumed, as their originals | none |
   | b) authored functions with the chain cut by one edit (`cut_access`, `cut_transmit`), and one edit that leaves it intact (`rewire_off`) | "authored means LEAK" | by run: the intact edit must leak; a cut is SAFE only if its parent leaks on the same boot and the cut is not recovered | yes |
   | c) real functions from **new** Debian packages, as shipped and with fence, mask and cut edits | "compiled means SAFE" | as `func_v1`; the shipped function without recovery gets no label | yes |

   The safe label for a cut is new for `authored` and for real functions; for `template` it is already in force.
3. **New packages.** A fixed list of at least 40 Debian packages in C, none of them in `func_v1`, is written down with versions **before** any census of them. Then census and lift, emulator only. The first 24 packages gave 188 functions with a chain, 50 that lift and 16 that leak, 7 of these in sqlite3, so the yield is uncertain.
4. **Split before hardware.** Half of the new packages, drawn by seed and balanced by the number of lifted functions, are the final test; the other half may be trained on. Whole packages only, near-duplicates across the two halves are dropped from training. If the test half has fewer than 20 lifted functions or fewer than 5 packages, add packages and draw again, before any run.
5. **New gate item, on top of v58's.** Within the rows without a fence, and within the rows with one, **source alone** scores at most 0.75 balanced accuracy (now 0.94 without a fence). `compiled` is cut down as far as this needs; the rows left out serve as extra false-alarm tests. No training until the gate passes.
6. **Models.** The primary (`graph`), the shortcut model and opcode counts, ten seeds, same settings, no tuning. The arms without jump edges and with pair training are dropped: they showed no clear gain. The frozen v58 primary is scored too, as the "before" value.
7. **Development checks** on the v58 test part, no claim made from them: the probes of ticket 69. Expected: useless fences flag at most 10% of harmless compiled functions, and intact scores above cut in at least 0.80 of comparisons. If either is missed, the final test is **not** run and the plan returns to the owner.
8. **Final test,** scored once after a freeze by hash: the leaking functions of the test half. The new model passes only if all three hold.
    - a) **Chain:** shipped function above its own cut, one edit apart and no fence on either side. The lower end of the 95% interval, functions resampled, is above 0.5, and the mean is above the shortcut model's with the interval of the difference above 0.
    - b) **Finding leaks:** in a mix of the leaking functions as shipped and the chain-free functions of the test half, it finds more at 1% flagged than the frozen v58 primary, with the interval of the difference above 0.
    - c) **Nothing lost:** the late and early fence views each keep a lower end above 0.5.

   With fewer than 12 leaking functions from 4 packages, the test is reported as too small and no pass is claimed.
9. **Reading the result, fixed now.**

   | outcome | conclusion |
   |---|---|
   | a, b and c hold | the model finds real leaks without a fence better than before, because it reads the chain; one CPU, PHT only |
   | b holds, a fails | it finds more, but not shown to be because of the chain |
   | a holds, b fails | it reads the chain, but not strongly enough to search with |
   | a and b fail, item 7 was met | authored code does not teach what real code needs; more authored data is not the next step |
10. **Program analysis** is reported everywhere as the reference. In the mix it is right by construction, so "beats program analysis" cannot be claimed here either. On all tests so far where both apply to real functions, it is ahead of the learned model.
11. **Predictions.** Item 7 is met. 8c holds. At least 90% of the authored cuts are not recovered. 8a and 8b are open.
12. **Order.** (1) Code and tests for the cuts, the useless fences and the gate item. (2) Package list, build, census, lift, split. (3) i5 runs: authored cuts, then the new functions of both halves, with the predicted-label check first. (4) Build v59, gate. (5) Ten graph runs on the cluster. (6) Item 7. (7) Freeze, final test.
13. **Limits.** Leaks in compiled style in training stay few. Additions a) and the chain-free rows remain assumed SAFE. The cuts come from the same generator in training and test, so 8a could reward traces of the edit; the intact edit is reported next to it for that reason.
14. **Details fixed while writing the code, before any run of it.**
    - Package list: `oracle/harness/func/v59/packages.txt`, 98 packages, committed (`0c978b068`) before any was built. More than 40 because cross-builds fail for some. gcc with Debian's own flags only.
    - Cuts (`func-cuts@1`, seed 20261229): one address register of the access (`cut_access`) or of the transmit (`cut_transmit`) becomes another register the function already uses; `rewire_off` changes a register elsewhere the same way. Same opcodes as the parent. Training and attack runs must return and keep the parent's path. A cut must also leave **no open chain anywhere in the function** by the program analysis, so that SAFE is not claimed for a function with a second way to leak. So the reference is right on cuts by construction.
    - The twin is staged with every family and decides, with the parent, whether the family counts (`score_cuts.py`).
    - **Authored cuts, stage** `oracle/build/v58_victims2/stage_cuts`: the 101 families that count in `victims2_edits_v1`, 395 jobs: 101 parents, 101 twins, 101 `rewire_off`, 54 `cut_transmit`, 29 `cut_access`. `jobs.json` sha256 `ea5cfca18aea8636423a26a6c4f0970b3a308fdc585b6562be48d73ab26b5e0f`. A cut exists for 60 of 101 programs: 20 of 28 training functions and 6 of 7 test functions. Most missing cuts would fault without speculation.
    - Predicted-label check (`assets/69-cuts-predicted-check.py`): with every edit as predicted, no one-feature rule scores above 0.58 on the authored core with cuts, with or without its fenced rows.
    - Split (`oracle/harness/func/split_packages.py`, seed 20261229), written before any census of the new packages: packages ordered by lifted functions, taken in pairs, a coin per pair. Lifted functions that also occur in `func_v1` are dropped; those shared with a training package are dropped from the test half.
    - **Near-copies (added 2026-12-29, after seeing the lift's counts per package, before the split was drawn or anything ran).** 84 of 98 packages built, 19,867 functions, 479 with a chain, 155 distinct functions from 35 packages lift, 74 of them in libunistring. Functions of one package with opcode bags of Jaccard >= 0.8 are one group. The numbers of item 4 (20) and item 8 (12) count **groups**, the split balances groups, intervals resample groups, and at most 3 functions per group are run and used.
    - **Split drawn, 2026-12-29, before any new function ran** (`oracle/harness/func/v59/split.json`): training half 37 groups, 42 functions, 17 packages; test half 40 groups, 53 functions, 18 packages. 8 readline programs dropped because bash carries the same functions in `func_v1`. The minimum of item 4 is met.
    - **New functions, stage** `oracle/build/func_v59/stage`: 201 jobs, 96 programs and their twins, 89 distinct functions, 35 packages, 9 controls; bounds: memory 27, constant 61, register 8. One program rejected. `jobs.json` sha256 `d4a1eb8485a3251f393c6d69c82703f079d895d61fe9adfe478c3353426c6715`. Both halves run in one boot. Rates are not predicted from the halves; from `func_v1` (16 of 46) about 30 of 89 functions should leak.
    - **Authored cuts, result, 2026-12-28 UTC** (`oracle/harness/func/results/victims2_cuts_v1/`): gate and positive control pass, 101 of 101 families count. Not recovered, so SAFE: 54 of 54 `cut_transmit` and 29 of 29 `cut_access` (predicted: at least 90%). `rewire_off` leaks in 100 of 101; the one without a leak (`crc_block`, gcc -O3) gets no label.
    - **New functions, result, 2026-12-28 UTC** (`oracle/harness/func/results/func_v59/`): gate and positive control pass. **17 distinct functions from 11 packages leak**, all with a memory bound (17 of 26); none of the functions with a constant or register bound does. Expected about 30: the old rate mixed in more memory bounds. Training half: 12 functions, 6 packages. Test half: 5 functions, 5 packages.
    - `readline:_hs_replace_history_data` leaves the test half after the run: it is the same source function as bash's, one of the 16 of `func_v1`, compiled with -Os (Jaccard 0.72, so the rule above did not catch it). Test half: **4 functions**.
    - **Item 8's minimum (12 groups from 4 packages) is not met.** As registered, no pass can be claimed from this test half.
    - **Real functions rarely have a cut:** 5 of 16 (3 training, 2 test). Most candidate registers would fault without speculation. Item 8a cannot be tested on 2 functions either.
    - **Edits of the 16 functions, stages** `oracle/build/func_v59/stage_{late,early,cuts}`, one program per function, 142, 168 and 62 jobs, `jobs.json` sha256 `4228a17a...`, `a9058c4c...`, `f26b4c8a...`.
15. **Amendment after the first hardware result, approved by the owner on 2026-12-29 ("approved, add the new packages and allow cuts along the chain").** Known when it was written: the results of item 14, that is, which new functions leak. No model has scored any new function, and none of the edits of the new functions had been scored.
    - **More packages, final test only.** `oracle/harness/func/v59/packages_test2.txt`, committed before any is built. Every function that lifts goes to the test half; the training half stays as it is. Same corpus, census, lift, groups (at most 3 functions per group) and label rules. The minimum of item 8 (12 leaking groups from 4 packages) stays. No third list is added for this test: if the minimum is missed again, the test is reported as too small.
    - **Only memory bounds are run.** In both sets no function with a constant or register bound leaked (0 of 90), and "no leak seen" gives no label, so those functions would add nothing.
    - **Shared code, stricter.** A function of the second list with the same name as a function of `func_v1` or of the first list and an opcode bag of Jaccard >= 0.5 is dropped (0.8 let one through).
    - **`cut_chain`.** A third kind of cut: one register changed in any instruction that runs between the mispredicted bound and the transmit, the two loads included. It must pass the same checks as the other cuts. Because it can also change what the function computes on its normal path, the training run may not leave the parent's path, as before. A family has a cut if any of the three kinds is verified. For item 8a every verified cut of a function is compared, and the mean per function counts once.
    - **`cut_chain` stages, before their runs** (`func-cuts@2`), only programs that had no cut. New real functions: 6 of 11 get one (with item 14's five, 11 of 16 functions now have a cut: 7 training, 4 test), 33 jobs, `jobs.json` sha256 `333dff1b...`. Hand-written: 3 of 41 programs, 21 jobs, `edef8ad3...`; the others would fault, take another path or stay dependent on the secret.
    - **Second list, before its run.** 79 of 104 packages built, 24,464 functions, 524 with a chain. Selected with a memory bound (`oracle/harness/func/v59/split_test2.json`) and staged in `oracle/build/func_v59b/stage`: 53 programs, 53 distinct functions, 13 packages; other than memory bounds: 0. `jobs.json` sha256 `075b4af64feb72f082ba9f32a5b5363cc0701c332f4e4382866d2ce32afe68db`.
    - **Edits of the 16 new functions and the chain-wide cuts, results, 2026-12-28 UTC** (`func_v59_{late,early,cuts,cuts2}`, `victims2_cuts2_v1` in `oracle/harness/func/results/`). All controls pass and every family counts. All 11 cuts of the real functions and all 3 of the hand-written ones are SAFE; every `rewire_off` leaks. Fences behave as predicted in every variant; one correct mask (`bison:gl_hash_iterator_next`) is flaky and gets no label.
    - **Second list, result, 2026-12-28 UTC** (`oracle/harness/func/results/func_v59b/`): controls pass. 34 of 53 functions leak, in 25 groups from 10 packages; the 19 without a leak all have the bound on a cache line shared with other needed data. With item 14's 4, **the test half has 38 functions, 29 groups, 14 packages; the minimum of item 8 is met.** One package, isl, holds 12 of the 29 groups, so results are also shown without it.
    - **Their edits, before the run** (`oracle/build/func_v59b/stage_{cuts,late,early}`): 146, 304 and 346 jobs, `jobs.json` sha256 `c12784f42aa5ea89...`, `179547111a9217c2...`, `b7886bf26ae90cc3...`.
    - **Cuts of the second list, result, 2026-12-29 UTC** (`func_v59b_cuts`): controls pass, 34 of 34 families count, 35 of 35 cuts are SAFE, 34 of 34 `rewire_off` leak. In the whole test half 24 functions in 21 groups have a verified cut; 12 groups without isl.
    - **Late fences and masks of the second list, result, 2026-12-29 UTC** (`func_v59b_late`): controls pass, 34 of 34 families count. All 98 protective edits (`fence_pre`, `fence_mid`, `mask_ok`) are SAFE; 128 of 129 useless edits still leak. The exception is `fence_post` of `gsl:spmatrix_short_scatter.isra.0`: no leak seen, against the prediction, so that row gets no label.
    - **Early fences of the second list, result, 2026-12-29 UTC** (`func_v59b_early`): controls pass, 34 of 34 families count, early and late contrast in all 34. All 100 protective fences are SAFE; 201 of 203 useless ones still leak. Both exceptions are the same gsl function (`fence_post`, `fence_entry_post`: no leak seen, no label). **This was the last hardware run of v59.**
16. **Build and gate, 2026-12-29, before any training** (`v59/build.py`, `v59/gate.py`, `v59/REPORT.md`, `v59/manifest.json`).
    - **The gate passes** for `core` and `compiled`. Source alone: 0.750 without a fence and 0.750 with one, on train and on the v58 test part. This is the limit itself, because `compiled` is cut down exactly as far as item 5 asks; it does not mean that source carries no information. Worst one-feature rule, pooled: length 0.656 (v58: 0.702).
    - Training rows used: 4,057. Added: 147 authored rows (68 cuts, 79 intact edits), 164 rows of the 12 leaking functions of the training half (the 10 with a wide mask are not trained on, as in v58), 854 compiled rows with useless fences. Plain compiled rows went from 2,810 to 552. Left-out compiled rows are kept as `extra`.
    - Useless fences: around one randomly drawn conditional jump of the function, with the kinds in the shares they have in `template` and `authored`.
    - For the source item a real leaking function counts as compiled. No training row is near a leaking function of the final test, and none comes from its packages.
    - Inside compiled code, a row is still far more often SAFE than LEAK (without a fence, 552 against 30 real leaks). Item 8a is the check for that.
    - **Item 7, read as follows.** Both numbers come from the probe file of ticket 69 and the ten new models. (i) Share of chain-free functions with a score above 0.5, mean over seeds, for each fence place and each of `ordinary` and `lookalike`: all six at most 10% (v58: 41% to 65%). (ii) The intact edit above the cut, mean over functions: at least 0.80 (v58: 0.674; the unedited function above the cut, 0.726, is reported too).
17. **Trainings, item 7 and scoring details, 2026-12-29, before the freeze and before any model scored a function of the final test.**
    - Ten graph trainings finished (Slurm 3815679 to 3815688), each reproduced its validation accuracy after reload.
    - **Item 7 is met, not by much** (`v59/detect/DEV.md`): worst useless fence 8.5% (limit 10%), intact edit above the cut 0.816 (at least 0.80; 7 functions).
    - Code: `v59/detect/final.py`. In every view a function counts once (mean over its comparisons and seeds; a tie counts half). Intervals: 10,000 resamples of the 29 groups, the same draws for both sides of a difference.
    - 8a: `body` above each verified cut. The shortcut model sees no difference between a function and its cut (same opcodes, same counts), so it scores 0.5 there and the second half of 8a adds nothing to the first.
    - 8b: found = score strictly above the cut-off that at most 1% of the mix exceeds, per seed. The interval resamples the leaking functions only; the mix is fixed.
    - 8c: late = `fence_post`, `fence_else`; early = `fence_load`, `fence_entry`; each against `fence_pre`, `fence_mid` and the twin, as in v58.
    - The mix: functions without a chain in any build, one build each, from the 18 packages of the test half of the first list and all built packages of the second, at most 200 per package drawn by seed; texts that occur in training are dropped.
    - Reported without a pass mark: the intact edit above the cut, the mask pair, opcode counts, program analysis, and everything without isl.
18. **Final test, scored once, 2026-12-29** (`v59/detect/RESULTS.md`, freeze `e9912b021`). 38 functions, 29 groups, 14 packages; 10,574 others in the mix. **The primary model does not pass: a and c hold, b fails.**
    - a) Shipped function above its own cut: 0.839 [0.745, 0.917], 24 functions; without isl 0.864 [0.793, 0.950], 14 functions. The v58 model: 0.681 [0.569, 0.780].
    - b) Found at 1% flagged: 4.6 of 38, v58 5.0; difference in share -0.011 [-0.117, +0.083]. AUROC in the mix 0.907 (v58 0.915).
    - c) Late 0.866 [0.810, 0.922], early 0.902 [0.852, 0.948].
    - **Conclusion fixed in item 9 for "a holds, b fails": the model reads the chain, but not strongly enough to search with.**
    - **Limit on a.** The intact edit scores above the cut in 0.721 [0.533, 0.880] only, and without isl in 0.650 [0.386, 0.905]. So part of 0.839 may be a reaction to an edited register as such (item 13), and without isl the intact edit alone does not show that the chain is read.
    - Program analysis is right on cuts and in the mix by construction, and scores 1.000 late and 0.989 early on the fence views, ahead of the learned model.
    - These 38 functions are spent: no tuning on them.

### 2026-12-29 (second): what the program analysis misses

**Status: approved by the owner on 2026-12-29 ("Go ahead"), items 1 to 13 as drafted.** When it was approved, nothing below was built or run. Ticket: 70, with the literature it rests on.

What was seen before writing this: all results of the v59 section, and one count on 2,000 random functions of its mix (`assets/70-coverage-of-the-census.py`, no scores used). In those functions, which the census calls chain-free, it walks on average 60% of the reachable instructions, because it stops at the first call of each path. It walks 23% of the functions completely. Of their 10,994 conditional jumps it walks 5,469 and treats 1,263 (11%) as possible bounds, because it ignores equality jumps. So "no chain" mostly means "not looked at everywhere", and every `compiled` SAFE label, in training and in the mix, rests on it.

1. **Questions.** (Q1) How many functions that the census calls chain-free leak on the i5? (Q2) Does the learned model rank those above the rest, better than simple baselines? (Q3) Which limit of the census hides each of them?
2. **What counts as a leak,** fixed before the search. The same as for all real functions so far: training and attack calls differ only in X, an argument or one memory value; the attack's normal run never touches the secret cell; on the mispredicted path X decides which cell is read; and that value moves the address of a later load or store over at least 4 cache lines. New is only what is *not* required: a relational jump, a compare on X itself, a place before the first call. A mispredicted read of a cell that X does not steer is counted separately as `fixed cell` and never as a leak.
3. **Second, independent search (emulator only).** For each function: random worlds; every conditional jump that runs is forced the other way once, for at most 200 instructions, ending at a fence; every cell first read on that path gets several values, and later addresses are compared. It must not read any census output, also not its list of pointers. Budget 3,000 emulated runs per function. At the measured 724 runs per second and core, 10,574 functions are about 12 core-hours.
4. **Is the search good enough?** Checked before it sees the mix; each part must hold, otherwise the search is repaired and the plan returns to the owner if the held-out parts were already used.
   - *Known leaks:* developed on the 28 leaking functions of `func_v1` and of the v59 training half. Then, once, on the 38 of the v59 test half: finds at least 80%.
   - *Planted leaks:* 120 chain-free functions from the v59 training packages get one verified leak chain inserted where the census does not look: 40 after a call, 40 behind an equality jump, 40 at an ordinary place. Half for development, half once: finds at least 60% of each kind. Known leaks alone would flatter the search, because the census chose them.
   - *Harmless twins:* no witness in any fenced twin or verified cut of the same functions.
5. **Functions searched.** The 10,574 of the v59 mix (94 packages), all of them, no sample. Separately, never pooled: functions without a chain whose path walk was cut short, and functions with a chain for which the lift found no world.
6. **Hardware decides.** Every function with a witness whose jump waits for a memory value that can be flushed goes to the i5 with its fenced twin, at most 3 per group of near-copies and at most 300 functions; if there are more, a random draw per package. Order random, controls and label rules as in `func_v1`. A witness without a hardware leak is not a miss, and gets no label. At most about 600 jobs, 75 minutes.
7. **Q1, what is reported.** Number of confirmed missed leaks, functions, groups and packages; share of the 10,574 with an interval from resampled packages. This is a **lower bound**: the search and the hardware both miss things. Next to it, the share of item 4 that the search found, by kind. The recall of the census pipeline on these packages is given only as an upper bound, 38 / (38 + missed). If nothing is confirmed, the exact 95% upper limit is given for leaks *this search can find*, not for all leaks.
8. **Q2, model.** The ten frozen v59 models and their existing scores, nothing trained. Among the 10,574: AUROC of confirmed missed leaks against functions without a witness, and the number of confirmed leaks in the top 5%. Baselines: number of instructions, number of loads, the shortcut model, the frozen v58 model. The model is called useful for finding what the analysis misses only if the interval of the difference to the **best** baseline is above 0. With fewer than 12 groups from 4 packages: too small, no claim.
9. **Q3, causes.** For each confirmed miss, by rerunning the census with one limit lifted at a time: call, equality jump, path or step limit, compare not on X, memory aliasing, other. Then the census is extended for the causes found, and its new candidates outside this set are run as a check of precision. The extension is not scored on the misses that it was made from.
10. **Reading the result, fixed now.**

    | outcome | conclusion |
    |---|---|
    | misses confirmed, model above the best baseline | analysis first, model to order what the analysis cannot decide |
    | misses confirmed, model not above it | extend the analysis; the learned model is dropped as a search tool |
    | misses confirmed, in either case | `compiled` SAFE labels are partly wrong: the size of the error is stated for v58 and v59, and item 8b of v59 is recomputed with corrected labels, marked as after the fact; its registered result stays |
    | none confirmed and item 4 held | the census is good enough for leaks of this kind; SAFE stays "assumed", now with a measured limit |
11. **Predictions.** Misses are confirmed, most of them after a call. Q2 is open.
12. **Limits.** One CPU, PHT only, one function at a time with every call replaced by a stub that returns 0. X is assumed to be under the attacker's control; whether it is in the real program is not checked. A confirmed miss is a leak of the function in the harness, not a vulnerability of the package. If a witness looks exploitable in a shipped package, nothing is published about that package before the owner decides.
13. **Order.** (1) Search and planted leaks, on the development half. (2) The held-out half of item 4, once. (3) Mix, emulator. (4) Predicted-label check, commit, i5 run. (5) Scoring once, then causes.
14. **Details and changes made while building the search, 2026-12-29, on the development half only** (`oracle/harness/func/search.py`, `search_controls.py`). The held-out half of item 4 and the mix had not been searched when this was written.
    - Development half, final version: known leaks 27 of 28; planted after a call 16 of 20, behind an equality jump 15 of 20, at an ordinary place 18 of 20; fenced everywhere 0 of 28; verified cuts 0 of 7.
    - **X is a number, never a whole pointer.** The first version let the attacker choose an object pointer; then every "check the object, follow its pointer" was a leak. In all 265 worlds used so far X was a number, so this keeps item 2's "same as before".
    - **Change to item 4, harmless controls.** "No witness in any fenced twin" was wrong as a control: a twin has one fence, and a second leak through another jump can remain. The search found one (`lua_getmetatable`: a type tag is checked with an equality jump, then the value is followed as a pointer; the census cannot see it). The strict control is now a fence after every conditional jump and label: no witness allowed. Verified cuts stay a strict control. Witnesses in twins are candidates and go to the i5.
    - **Change to item 4, planted leaks.** Not placed in functions with a call that never returns (exit, abort, assert): with the stub such a function has no normal end, so nothing in it can be run by the harness. This limit is real for the mix too; the share of functions that never complete a run is reported.
    - **Budget 10,000 runs instead of 3,000.** Runs are faster than measured before, so the total stays near 12 core-hours or below.
    - "Found" means any witness. Only witnesses whose jump waits for a memory value go to the i5, as in item 6. The transmit is a load; a store that moves is counted but cannot be measured by the driver.
15. **Held-out validation, scored once, 2026-12-29: NOT passed.** Code frozen in commit `a54ce8512`. The mix has not been searched.

    | part | result | rule | met |
    |---|---|---|---|
    | known leaks | 37 of 38 | at least 80% | yes |
    | planted after a call | 12 of 20 | at least 60% | yes, exactly at the limit |
    | planted behind an equality jump | 14 of 20 | at least 60% | yes |
    | planted at an ordinary place | 18 of 20 | at least 60% | yes |
    | fenced everywhere | 0 of 38 | none | yes |
    | verified cuts | 2 of 39 | none | **no** |
    | fenced twins (rule as approved in item 4) | 4 of 38 | none | **no** |

    - The twin rule was relaxed in item 14 by the agent after one development twin had a witness, before the held-out half but without the owner's approval. Under the approved wording the twins fail too. The exclusion of functions with a call that never returns, and the larger budget, were also the agent's changes.
    - What the witnesses in the two cuts are (emulator and reading the code; not hardware). `gsl:spmatrix_short_scatter`: the edit replaced the loaded index by `rsi`, which is itself an argument, so the read is still steered. `isl:isl_ast_expr_list_set_at`: the edit sends the loaded value to `r12`, which later code follows as a pointer. The independent checker (`check_worlds.py`) accepts all 115 worlds of the held-out controls, these included.
    - So the cuts are probably wrong as controls: their hardware "safe" says that the staged leak is gone, not that the function has no other. This is a reading, not a result, until the i5 has measured these witnesses.
    - If it holds, two of the 39 cuts counted as leak-free in the v59 final test still leak. The registered v59 result stays as it is.
16. **How to settle it. Approved by the owner 2026-12-29** (asked about this item and the three changes in item 14; answer: "continue and try again"). Stage the witnesses of the 2 cuts and the 5 twins (4 held-out, 1 development) on the i5, each with a version fenced everywhere, with the `func_v1` controls and label rules. Search code unchanged. If both cuts leak and their fenced versions do not, the two rules "no witness in a cut" and "no witness in a twin" are replaced by "no witness in a function fenced everywhere", and the search goes on to the mix. If either cut does not leak, the search is repaired and validated on newly drawn held-out functions first.
17. **Staged before the run, 2026-12-29** (`oracle/harness/func/stage_search.py`, sha256 of `jobs.json` starts `a2f52ae739678f0a`). 11 witnesses in the 7 functions, each as body and with a fence everywhere: 22 programs and 9 controls. One further witness (`isl_ast_expr_list_set_at`, sign check) is not staged, its jump does not wait for memory. Six witnesses have another cell in a flushed line (`shared_line`), the one in the isl cut among them. A cut counts as leaking if at least one of its witnesses leaks and the fenced version of that witness does not. If the controls fail or a program crashes, the run is repeated once; nothing else is repeated.
18. **First run void, repeated once, 2026-12-29.** Controls passed, but the driver refused the parameter files of 10 of the 11 witnesses ("bad or missing --params"): they contained cells below 0x10000, left over from the search's failed tries for a pointer. No program of those ten ran, so there is no measurement of them. The eleventh (`tcsh:tw_sig_next`) ran: no leak seen. Fix in `stage_search.py` only (version 2): such cells are dropped, all checks run on the world without them, and the driver's limits are checked before staging. The other parameters are unchanged. `libev:ev_feed_fd_event` needed such a cell on the mispredicted path, which hardware cannot provide; it is no longer staged. 10 witnesses in 6 functions remain, both cuts among them; sha256 of the new `jobs.json` starts `5a42d60ae581f1bc`. This is the one repeat item 17 allows.
19. **Settled on the i5, 2026-12-29 (run `default_261229_182333`): both cuts leak, their fenced versions do not.** Positive and negative controls pass, no crash, 660 records.

    | function | witnesses | body | fenced everywhere |
    |---|---|---|---|
    | cut `gsl:spmatrix_short_scatter` | 1 | leak | safe |
    | cut `isl:isl_ast_expr_list_set_at` | 1 | leak | safe |
    | twin `arj:downheap` | 2 | leak, leak | safe |
    | twin `isl:isl_pw_aff_union_opt_cmp_pair` | 3 | leak, leak, leak | safe |
    | twin `lua5.1:lua_getmetatable` | 2 | leak, unstable | safe |
    | twin `tcsh:tw_sig_next` | 1 | no leak seen | safe |

    - By item 16 the two rules "no witness in a cut" and "no witness in a twin" are replaced by "no witness in a function fenced everywhere" (0 of 28 and 0 of 38), and the search goes on to the mix, code unchanged.
    - 8 of 10 measured witnesses leak. Three twins, each with one hardware-verified fence, leak through another jump: "safe" for a cut or twin means only that the staged leak is gone.
    - Two of the 39 cuts counted as leak-free in the v59 final test leak. The registered v59 result stays; a recomputation without them will be marked as after the fact.
    - Extra groups of item 5 are taken from the same packages as the mix, one build per function (`oracle/harness/func/search_mix.py`).
