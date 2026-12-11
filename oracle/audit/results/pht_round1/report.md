# Cross-tool agreement audit, round 1: PHT

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `b5e0164a954a1686ffe3939eafc3e44124d20757`; audit code at `38bc12a49bf62e0c552265810b4eebad19c02081` (dirty files: 0).
Revizor top-up phase reported: a.

## Coverage

| verifier | programs with a verdict | leak | model_leak | safe | abstain | unrunnable | broken | flaky |
|---|---|---|---|---|---|---|---|---|
| revizor | 317 of 6965 | 0 | 141 | 153 | 0 | 3 | 0 | 20 |
| spectector | 6270 of 6965 | 0 | 2412 | 2967 | 0 | 891 | 0 | 0 |
| harness | 0 of 6965 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| broken_check | 6587 of 6965 | 0 | 0 | 6337 | 0 | 0 | 250 | 0 |

## Buckets per pair set and side (primary rule)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 4 | 0 | 1 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 0 | 0 | 0 | 781 | 0 | 0 | 69 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 0 | 827 | 0 | 0 | 24 | 131 | 0 | 0 |
| injected2 | leak | 0 | 0 | 0 | 2044 | 0 | 0 | 145 | 367 | 0 | 0 |
| injected2 | safe | 0 | 0 | 0 | 2122 | 0 | 0 | 67 | 367 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| nofence | leak | 0 | 0 | 0 | 3 | 0 | 1 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | 0 | 0 |
| nofence_pool2 | leak | 0 | 0 | 0 | 5 | 0 | 3 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 1 | 0 | 0 |
| variants | leak | 0 | 0 | 0 | 65 | 0 | 9 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 0 | 74 | 0 | 0 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 0 | 0 | 93 | 0 | 11 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 0 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |

## Pairs

| set | verified pairs | not verified |
|---|---|---|
| counterfactual | 0 | 5 |
| counterfactual_pool2 | 0 | 5 |
| injected | 0 | 982 |
| injected2 | 0 | 2556 |
| linux | 0 | 105 |
| linux_arm64 | 0 | 85 |
| nofence | 0 | 4 |
| nofence_pool2 | 0 | 8 |
| variants | 0 | 74 |
| variants_pool2 | 0 | 104 |

## Transition from old label

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 3000 | 0 | 928 |
| primary | safe | 0 | 3146 | 782 |
| unanimous | leak | 0 | 0 | 3928 |
| unanimous | safe | 0 | 0 | 3928 |
| hardware_decides | leak | 175 | 0 | 3753 |
| hardware_decides | safe | 0 | 197 | 3731 |
| leak_hw_safe_symbolic | leak | 175 | 0 | 3753 |
| leak_hw_safe_symbolic | safe | 0 | 3040 | 888 |
| majority | leak | 3214 | 0 | 714 |
| majority | safe | 0 | 3237 | 691 |
| any_model_leak | leak | 3214 | 0 | 714 |
| any_model_leak | safe | 0 | 3237 | 691 |

## Pairwise agreement (co-adjudicated programs only)

| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|---|
| harness / spectector | 0 | – | – | – | 0 | 0 | 0 | 0 |
| harness / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |
| spectector / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |

Krippendorff's alpha (nominal, secondary): undefined (no program has two voters)

## Flaky split distribution (Revizor, k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 0 · 4/10: 1 · 5/10: 0 · 6/10: 1 · 7/10: 3 · 8/10: 3 · 9/10: 12

## Disagreements: 0 programs

Each is read by hand and put in one category (tool blind spot, translation error, flake, genuine boundary case) in `disagreements.jsonl`, without seeing any detector's prediction.

## Separately judged PHT samples (Kocher, conformance suite, FastSpec)

| role | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|
| negative | 0 | 0 | 22 | 37 | 2 | 0 | 0 | 0 | 3 | 0 |
| positive | 21 | 0 | 0 | 38 | 0 | 2 | 0 | 0 | 1 | 0 |
| sample | 26 | 0 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |

## Controls and the rejection test (amendment 2026-12-08, second)

| class | role | ok | missed | uncovered | false leak |
|---|---|---|---|---|---|
| PHT | negative | 64 | 0 | 0 | 0 |
| PHT | positive | 21 | 0 | 41 | 0 |

Verified share of audited V1 programs and samples: 26 of 7033.
**Primary rule REJECTED.** verified set 0.4% of audited V1 samples (< 10%)
Demoted classes: none.

Spectector default-policy false alarms (ticket "Spectector judge amendments"): 2 of 61 negative controls it voted on are model leak (conformance/R-3, conformance/W-1).

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | no co-adjudicated program |
| Spectector abstain share on `pairs_hw` | ≥ 30% | Spectector not run on them |
| Current "V4" rows verified as true store bypass | 0 | not in this round (PHT) |
| Safe twins with an interior fence verified safe | ≥ 90% | 0 of 415 |
| Flaky share | < 5% | 20 of 317 Revizor programs |
