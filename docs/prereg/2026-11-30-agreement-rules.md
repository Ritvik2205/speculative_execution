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
