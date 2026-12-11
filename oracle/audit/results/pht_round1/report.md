# Cross-tool agreement audit, round 1: PHT

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `d765d98a7bdd84bcbea587bc1e96f34874861314`; audit code at `1ad4dbe2bf7b361d1048f6a5a7a4f87953eb0705` (dirty files: 1).
Revizor top-up phase reported: b.

## Coverage

| verifier | programs with a verdict | leak | model_leak | safe | abstain | unrunnable | broken | flaky |
|---|---|---|---|---|---|---|---|---|
| revizor | 661 of 7309 | 0 | 285 | 333 | 0 | 7 | 0 | 36 |
| spectector | 6270 of 7309 | 0 | 2412 | 2967 | 0 | 891 | 0 | 0 |
| harness | 0 of 7309 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| broken_check | 6931 of 7309 | 0 | 0 | 6681 | 0 | 0 | 250 | 0 |

## Buckets per pair set and side (primary rule)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 0 | 0 | 0 | 781 | 0 | 0 | 69 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 0 | 827 | 0 | 0 | 24 | 131 | 0 | 0 |
| injected2 | leak | 0 | 0 | 0 | 2044 | 0 | 0 | 145 | 367 | 0 | 0 |
| injected2 | safe | 0 | 0 | 0 | 2122 | 0 | 0 | 67 | 367 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| nofence | leak | 0 | 0 | 0 | 17 | 0 | 1 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 5 | 0 | 0 |
| nofence_pool2 | leak | 0 | 0 | 0 | 27 | 0 | 6 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 0 | 31 | 0 | 0 | 0 | 2 | 0 | 0 |
| variants | leak | 0 | 0 | 0 | 245 | 0 | 42 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 0 | 286 | 0 | 1 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 0 | 0 | 372 | 0 | 39 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 0 | 411 | 0 | 0 | 0 | 0 | 0 | 0 |

## Pairs

| set | verified pairs | not verified |
|---|---|---|
| counterfactual | 0 | 19 |
| counterfactual_pool2 | 0 | 23 |
| injected | 0 | 982 |
| injected2 | 0 | 2556 |
| linux | 0 | 105 |
| linux_arm64 | 0 | 85 |
| nofence | 0 | 18 |
| nofence_pool2 | 0 | 33 |
| variants | 0 | 287 |
| variants_pool2 | 0 | 411 |

## Transition from old label

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 3525 | 0 | 994 |
| primary | safe | 0 | 3732 | 787 |
| unanimous | leak | 0 | 0 | 4519 |
| unanimous | safe | 0 | 0 | 4519 |
| hardware_decides | leak | 700 | 0 | 3819 |
| hardware_decides | safe | 0 | 783 | 3736 |
| leak_hw_safe_symbolic | leak | 700 | 0 | 3819 |
| leak_hw_safe_symbolic | safe | 0 | 3040 | 1479 |
| majority | leak | 3739 | 0 | 780 |
| majority | safe | 0 | 3823 | 696 |
| any_model_leak | leak | 3739 | 0 | 780 |
| any_model_leak | safe | 0 | 3823 | 696 |

## Pairwise agreement (co-adjudicated programs only)

| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|---|
| harness / spectector | 0 | – | – | – | 0 | 0 | 0 | 0 |
| harness / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |
| spectector / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |

Krippendorff's alpha (nominal, secondary): undefined (no program has two voters)

## Flaky split distribution (Revizor, k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 1 · 4/10: 1 · 5/10: 0 · 6/10: 2 · 7/10: 5 · 8/10: 4 · 9/10: 23

## Disagreements: 0 programs

Each is read by hand and put in one category (tool blind spot, translation error, flake, genuine boundary case) in `disagreements.jsonl`, without seeing any detector's prediction.

## Separately judged PHT samples (Kocher, conformance suite, FastSpec)

| role | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|
| negative | 0 | 0 | 22 | 40 | 2 | 0 | 0 | 0 | 0 | 0 |
| positive | 21 | 0 | 0 | 39 | 0 | 2 | 0 | 0 | 0 | 0 |
| sample | 26 | 0 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |

## Controls and the rejection test (amendment 2026-12-08, second)

| class | role | ok | missed | uncovered | false leak |
|---|---|---|---|---|---|
| PHT | negative | 64 | 0 | 0 | 0 |
| PHT | positive | 21 | 0 | 41 | 0 |

Verified share of audited V1 programs and samples: 26 of 7377.
**Primary rule REJECTED.** verified set 0.4% of audited V1 samples (< 10%)
Demoted classes: none.

Spectector default-policy false alarms (ticket "Spectector judge amendments"): 2 of 61 negative controls it voted on are model leak (conformance/R-3, conformance/W-1).

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | no co-adjudicated program |
| Spectector abstain share on `pairs_hw` | ≥ 30% | Spectector not run on them |
| Current "V4" rows verified as true store bypass | 0 | not in this round (PHT) |
| Safe twins with an interior fence verified safe | ≥ 90% | 0 of 585 |
| Flaky share | < 5% | 36 of 661 Revizor programs |
