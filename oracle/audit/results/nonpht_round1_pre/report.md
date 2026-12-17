# INTERIM (pre-top-up snapshot): Cross-tool agreement audit, round 1: classes other than PHT

**Interim.** Written before any class top-up run: the only 10-replay Revizor data are the flake re-run's SMT-on cells. Every number below changes when phases s and c complete. Not the round 1 result.

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `3a6247f7084b219b833d8e6f28cadbf4b07e1f53` (amendments 2026-12-05, 2026-12-08 J1-J3, second, third, fourth, 2026-12-17 third); audit code at `735858bc5b111129f4042298ff702eb203595d77` (dirty files under oracle/audit: 1).
Control registry `oracle/controls/controls.json` checked against the frozen sha256.
Sample: seed 20261217, 100 pairs per class, stratified by pair file and kind (`oracle/revizor/results/class_topup/topup_meta.json`). Pairs outside the sample are uncovered.

## Class mapping

| pair class | mechanism class | pair sides | distinct programs (sequence key) |
|---|---|---|---|
| L1TF | L1TF | 1676 | 841 |
| MDS | stale_data_assist_forwarding | 1032 | 510 |
| SPECTRE_V4 | unknown_mechanism | 1322 | 738 |

SPECTRE_V4 pair programs with a conditional branch (read from the archived `program.asm`): 0 of 738. Those would be PHT and leave this report.

No pair of class SPECTRE_V2, SPECTRE_RSB, RETBLEED, BHI or INCEPTION exists in the audit pair files; branch target injection and return misprediction have controls and samples only.

## L1TF → L1TF

Population 838 pairs; sample 100 pairs, 179 programs (sequence keys); 738 pairs outside the sample are uncovered.
Sampler record: 179 archived programs, 6 already with 10 SMT-on replays in the flake re-run, 173 in phase s.

### Coverage (Revizor, 10 replays)

| source | verdict | programs |
|---|---|---|
| flake_rerun_261203 | flaky | 2 |
| flake_rerun_261203 | model_leak | 4 |
| uncovered | – | 173 |

### Buckets per pair kind and side (primary rule)

| kind / side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier | uncovered |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cf_fencepass|cf_nonleak / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| cf_fencepass|cf_nonleak / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| cf_nofence_non|cf_nofence_ess / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| cf_nofence_non|cf_nofence_ess / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| entry|after_load / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| entry|after_load / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| entry|fence_all / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| entry|fence_all / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| entry|twin / leak | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 13 |
| entry|twin / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|after_load / leak | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 13 |
| tail|after_load / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|fence_all / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|fence_all / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|twin / leak | 0 | 0 | 0 | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 11 |
| tail|twin / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |

`uncovered`: no 10-replay Revizor verdict yet (the primary rule would put it in all_abstain).

### Pairs

| kind | verified pairs | not verified | of which both sides tier C, leak / safe |
|---|---|---|---|
| cf_fencepass|cf_nonleak | 0 | 5 | 0 |
| cf_nofence_non|cf_nofence_ess | 0 | 9 | 0 |
| entry|after_load | 0 | 15 | 0 |
| entry|fence_all | 0 | 15 | 0 |
| entry|twin | 0 | 14 | 0 |
| tail|after_load | 0 | 14 | 0 |
| tail|fence_all | 0 | 14 | 0 |
| tail|twin | 0 | 14 | 0 |

### Transition from old label (sampled pair sides)

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 4 | 0 | 96 |
| primary | safe | 0 | 0 | 100 |
| unanimous | leak | 4 | 0 | 96 |
| unanimous | safe | 0 | 0 | 100 |
| hardware_decides | leak | 4 | 0 | 96 |
| hardware_decides | safe | 0 | 0 | 100 |
| leak_hw_safe_symbolic | leak | 4 | 0 | 96 |
| leak_hw_safe_symbolic | safe | 0 | 0 | 100 |
| majority | leak | 4 | 0 | 96 |
| majority | safe | 0 | 0 | 100 |
| any_model_leak | leak | 4 | 0 | 96 |
| any_model_leak | safe | 0 | 0 | 100 |

### Flaky split distribution (k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 0 · 4/10: 0 · 5/10: 0 · 6/10: 1 · 7/10: 1 · 8/10: 0 · 9/10: 0

Pairwise agreement, 2×2 tables and Krippendorff's alpha: undefined. Revizor is the only round 1 voter on these programs, so no program is co-adjudicated.
Disagreements: 0.

## MDS → stale_data_assist_forwarding

Population 516 pairs; sample 100 pairs, 178 programs (sequence keys); 416 pairs outside the sample are uncovered.
Sampler record: 178 archived programs, 10 already with 10 SMT-on replays in the flake re-run, 168 in phase s.

### Coverage (Revizor, 10 replays)

| source | verdict | programs |
|---|---|---|
| flake_rerun_261203 | model_leak | 5 |
| flake_rerun_261203 | safe | 5 |
| uncovered | – | 168 |

### Buckets per pair kind and side (primary rule)

| kind / side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier | uncovered |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cf_fencepass|cf_nonleak / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| cf_fencepass|cf_nonleak / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| cf_nofence_non|cf_nofence_ess / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| cf_nofence_non|cf_nofence_ess / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| entry|after_load / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| entry|after_load / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| entry|fence_all / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| entry|fence_all / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| entry|twin / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| entry|twin / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|after_load / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| tail|after_load / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| tail|entry / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| tail|entry / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| tail|fence_all / leak | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 13 |
| tail|fence_all / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 14 |
| tail|twin / leak | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| tail|twin / safe | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

`uncovered`: no 10-replay Revizor verdict yet (the primary rule would put it in all_abstain).

### Pairs

| kind | verified pairs | not verified | of which both sides tier C, leak / safe |
|---|---|---|---|
| cf_fencepass|cf_nonleak | 0 | 3 | 0 |
| cf_nofence_non|cf_nofence_ess | 0 | 9 | 0 |
| entry|after_load | 0 | 14 | 0 |
| entry|fence_all | 0 | 14 | 0 |
| entry|twin | 0 | 14 | 0 |
| tail|after_load | 0 | 15 | 0 |
| tail|entry | 0 | 2 | 0 |
| tail|fence_all | 0 | 15 | 0 |
| tail|twin | 0 | 14 | 0 |

### Transition from old label (sampled pair sides)

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 6 | 0 | 94 |
| primary | safe | 0 | 6 | 94 |
| unanimous | leak | 6 | 0 | 94 |
| unanimous | safe | 0 | 6 | 94 |
| hardware_decides | leak | 6 | 0 | 94 |
| hardware_decides | safe | 0 | 6 | 94 |
| leak_hw_safe_symbolic | leak | 6 | 0 | 94 |
| leak_hw_safe_symbolic | safe | 0 | 0 | 100 |
| majority | leak | 6 | 0 | 94 |
| majority | safe | 0 | 6 | 94 |
| any_model_leak | leak | 6 | 0 | 94 |
| any_model_leak | safe | 0 | 6 | 94 |

### Flaky split distribution (k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 0 · 4/10: 0 · 5/10: 0 · 6/10: 0 · 7/10: 0 · 8/10: 0 · 9/10: 0

Pairwise agreement, 2×2 tables and Krippendorff's alpha: undefined. Revizor is the only round 1 voter on these programs, so no program is co-adjudicated.
Disagreements: 0.

## SPECTRE_V4 → unknown_mechanism

Population 661 pairs; sample 100 pairs, 187 programs (sequence keys); 561 pairs outside the sample are uncovered.
Sampler record: 187 archived programs, 9 already with 10 SMT-on replays in the flake re-run, 178 in phase s.

### Coverage (Revizor, 10 replays)

| source | verdict | programs |
|---|---|---|
| flake_rerun_261203 | model_leak | 5 |
| flake_rerun_261203 | safe | 4 |
| uncovered | – | 178 |

### Buckets per pair kind and side (primary rule)

| kind / side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier | uncovered |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cf_fencepass|cf_after_bypass / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| cf_fencepass|cf_after_bypass / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| cf_fencepass|cf_nonleak / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 |
| cf_fencepass|cf_nonleak / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| cf_nofence_ess|cf_nofence_non / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| cf_nofence_ess|cf_nofence_non / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| cf_nofence_non|cf_nofence_ess / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| cf_nofence_non|cf_nofence_ess / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| cf_nonleak|cf_after_bypass / leak | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| cf_nonleak|cf_after_bypass / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| entry|fence_all / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| entry|fence_all / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| entry|shifted / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| entry|shifted / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| entry|twin / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| entry|twin / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |
| tail|entry / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| tail|entry / safe | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| tail|fence_all / leak | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 11 |
| tail|fence_all / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| tail|shifted / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| tail|shifted / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| tail|twin / leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |
| tail|twin / safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12 |

`uncovered`: no 10-replay Revizor verdict yet (the primary rule would put it in all_abstain).

### Pairs

| kind | verified pairs | not verified | of which both sides tier C, leak / safe |
|---|---|---|---|
| cf_fencepass|cf_after_bypass | 0 | 10 | 0 |
| cf_fencepass|cf_nonleak | 0 | 8 | 0 |
| cf_nofence_ess|cf_nofence_non | 0 | 1 | 0 |
| cf_nofence_non|cf_nofence_ess | 0 | 10 | 0 |
| cf_nonleak|cf_after_bypass | 0 | 2 | 0 |
| entry|fence_all | 0 | 11 | 0 |
| entry|shifted | 0 | 10 | 0 |
| entry|twin | 0 | 10 | 0 |
| tail|entry | 0 | 2 | 1 |
| tail|fence_all | 0 | 12 | 0 |
| tail|shifted | 0 | 12 | 0 |
| tail|twin | 0 | 12 | 0 |

### Transition from old label (sampled pair sides)

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 5 | 0 | 95 |
| primary | safe | 0 | 4 | 96 |
| unanimous | leak | 5 | 0 | 95 |
| unanimous | safe | 0 | 4 | 96 |
| hardware_decides | leak | 5 | 0 | 95 |
| hardware_decides | safe | 0 | 4 | 96 |
| leak_hw_safe_symbolic | leak | 5 | 0 | 95 |
| leak_hw_safe_symbolic | safe | 0 | 0 | 100 |
| majority | leak | 5 | 0 | 95 |
| majority | safe | 0 | 4 | 96 |
| any_model_leak | leak | 5 | 0 | 95 |
| any_model_leak | safe | 0 | 4 | 96 |

### Flaky split distribution (k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 0 · 4/10: 0 · 5/10: 0 · 6/10: 0 · 7/10: 0 · 8/10: 0 · 9/10: 0

Pairwise agreement, 2×2 tables and Krippendorff's alpha: undefined. Revizor is the only round 1 voter on these programs, so no program is co-adjudicated.
Disagreements: 0.

## Outside the sample

1545 pair programs are outside the sample and uncovered in round 1. The flake re-run has 10 SMT-on replays for some of them; shown as context only, never as labels:

| class | flake re-run verdict | programs |
|---|---|---|
| L1TF | flaky | 1 |
| L1TF | model_leak | 11 |
| L1TF | safe | 25 |
| MDS | model_leak | 8 |
| MDS | safe | 13 |
| SPECTRE_V4 | flaky | 3 |
| SPECTRE_V4 | model_leak | 10 |
| SPECTRE_V4 | safe | 17 |
| SPECTRE_V4 | unrunnable | 1 |

## Controls (amendment 2026-12-08, second: per-class demotion, no rejection outside PHT)

| control | registry class | mechanism | role | verdicts | bucket | outcome |
|---|---|---|---|---|---|---|
| own/V4-1 | SPECTRE_V4 | store_bypass | positive | harness=leak, spectector_combined=model_leak | verified_leak | ok |
| own/V4-2 | SPECTRE_V4 | store_bypass | negative | harness=safe, spectector_combined=safe | single_verifier | ok |
| revizor_upstream/spectre_v2/fenced | SPECTRE_V2 | branch_target_injection | negative | spectector_combined=abstain | all_abstain | ok (no vote) |
| revizor_upstream/spectre_v2/orig | SPECTRE_V2 | branch_target_injection | positive | spectector_combined=abstain | all_abstain | uncovered |
| revizor_upstream/spectre_ret/fenced | SPECTRE_RSB | return_misprediction | negative | spectector_combined=abstain | all_abstain | ok (no vote) |
| revizor_upstream/spectre_ret/orig | SPECTRE_RSB | return_misprediction | positive | spectector_combined=abstain | all_abstain | uncovered |
| revizor/L1TF/violation-260811-075907/fence_all | L1TF | L1TF | negative | none | all_abstain | ok (no vote) |
| revizor/L1TF/violation-260811-075907/original | L1TF | L1TF | positive | none | all_abstain | uncovered |
| revizor/L1TF/violation-260811-080043/fence_all | L1TF | L1TF | negative | none | all_abstain | ok (no vote) |
| revizor/L1TF/violation-260811-080043/original | L1TF | L1TF | positive | none | all_abstain | uncovered |
| revizor/L1TF/violation-260811-080235/fence_all | L1TF | L1TF | negative | none | all_abstain | ok (no vote) |
| revizor/L1TF/violation-260811-080235/original | L1TF | L1TF | positive | none | all_abstain | uncovered |
| revizor/MDS/violation-260918-124008/fence_all | MDS | stale_data_assist_forwarding | negative | none | all_abstain | ok (no vote) |
| revizor/MDS/violation-260918-124008/original | MDS | stale_data_assist_forwarding | positive | none | all_abstain | uncovered |
| revizor/MDS/violation-260918-124203/fence_all | MDS | stale_data_assist_forwarding | negative | none | all_abstain | ok (no vote) |
| revizor/MDS/violation-260918-124203/original | MDS | stale_data_assist_forwarding | positive | none | all_abstain | uncovered |
| revizor/MDS/violation-260918-124413/fence_all | MDS | stale_data_assist_forwarding | negative | none | all_abstain | ok (no vote) |
| revizor/MDS/violation-260918-124413/original | MDS | stale_data_assist_forwarding | positive | none | all_abstain | uncovered |
| revizor/SPECTRE_V4/violation-260907-191158/fence_all | SPECTRE_V4 | unknown_mechanism | negative | none | all_abstain | ok (no vote) |
| revizor/SPECTRE_V4/violation-260907-191158/original | SPECTRE_V4 | unknown_mechanism | positive | none | all_abstain | uncovered |
| revizor/SPECTRE_V4/violation-260907-191436/fence_all | SPECTRE_V4 | unknown_mechanism | negative | none | all_abstain | ok (no vote) |
| revizor/SPECTRE_V4/violation-260907-191436/original | SPECTRE_V4 | unknown_mechanism | positive | revizor=model_leak | single_verifier | uncovered |
| revizor/SPECTRE_V4/violation-260907-191654/fence_all | SPECTRE_V4 | unknown_mechanism | negative | none | all_abstain | ok (no vote) |
| revizor/SPECTRE_V4/violation-260907-191654/original | SPECTRE_V4 | unknown_mechanism | positive | revizor=model_leak | single_verifier | uncovered |

| mechanism | role | ok | of which negative with no label (no vote) | missed | uncovered | false leak |
|---|---|---|---|---|---|---|
| store_bypass | negative | 1 | 0 | 0 | 0 | 0 |
| store_bypass | positive | 1 | – | 0 | 0 | 0 |
| branch_target_injection | negative | 1 | 1 | 0 | 0 | 0 |
| branch_target_injection | positive | 0 | – | 0 | 1 | 0 |
| return_misprediction | negative | 1 | 1 | 0 | 0 | 0 |
| return_misprediction | positive | 0 | – | 0 | 1 | 0 |
| L1TF | negative | 3 | 3 | 0 | 0 | 0 |
| L1TF | positive | 0 | – | 0 | 3 | 0 |
| stale_data_assist_forwarding | negative | 3 | 3 | 0 | 0 | 0 |
| stale_data_assist_forwarding | positive | 0 | – | 0 | 3 | 0 |
| unknown_mechanism | negative | 3 | 3 | 0 | 0 | 0 |
| unknown_mechanism | positive | 0 | – | 0 | 3 | 0 |

Demoted classes (a missed positive or a negative labelled leak): none. Rejection of the primary rule is evaluated on PHT only (PHT round 1).
Revizor upstream `spectre_v2` / `spectre_ret` controls: Revizor has no vote (its hardware runs in ticket 31 used 4 seeds, not 10 replays of recorded inputs); Spectector-Combined was not run on them (the matrix's abstain is its default cell for Revizor programs). They are uncovered.
Spectector-Combined is shown on the store-bypass rows as context: it is not a round 1 voter on store bypass (amendment 2026-12-08, fourth), so the primary rule ignores it there.

## Separately judged samples (blind-spot matrix, not controls)

| sample | mechanism | expected | verdicts | bucket |
|---|---|---|---|---|
| conformance/RET-1 | return_misprediction | leak | spectector_combined=abstain | all_abstain |
| conformance/V2-1 | branch_target_injection | leak | spectector_combined=model_leak | single_verifier |
| conformance/V2-2 | branch_target_injection | leak | spectector_combined=abstain | all_abstain |
| conformance/V2-3 | branch_target_injection | leak | spectector_combined=abstain | all_abstain |
| conformance/V4-3 | store_bypass | leak | harness=leak, spectector_combined=safe | verified_leak |
| generated/rl_SPECTRE_V2_x86_64_r4_s38_1ad2ef32 | branch_target_injection | None | none | all_abstain |

## Unverified classes

RETBLEED, BHI and INCEPTION: no row of these classes exists in the audit pair files (pairs_hw.jsonl, pairs_hw_pool2.jsonl, pairs_injected.jsonl, pairs_injected2_train.jsonl, pairs_injected2_val.jsonl, pairs_injected2_test.jsonl, pairs_linux.jsonl); nothing to report.

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| Current "V4" rows verified as true store bypass | 0 | 0 (all 738 "V4" pair programs are class unknown_mechanism; none is store bypass, so none can be verified as one) |
| Flaky share | < 5% | 2 of 25 sampled programs with 10 replays |
| V1 agreement, Spectector abstain share, fenced twins verified safe | – | PHT only, not this report |
