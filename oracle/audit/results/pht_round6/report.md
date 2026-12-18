# Cross-tool agreement audit, round 6: PHT

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `75251ae3d378e49404142b37ee641d94e34d4145`; audit code at `75251ae3d378e49404142b37ee641d94e34d4145` (dirty files: 4).
Revizor top-up phase reported: b.

## Coverage

| verifier | programs with a verdict | leak | model_leak | safe | abstain | unrunnable | broken | flaky |
|---|---|---|---|---|---|---|---|---|
| revizor | 661 of 7309 | 0 | 285 | 333 | 0 | 7 | 0 | 36 |
| spectector | 6931 of 7309 | 0 | 2576 | 3035 | 429 | 891 | 0 | 0 |
| harness | 606 of 7309 | 227 | 0 | 137 | 22 | 0 | 220 | 0 |
| broken_check | 6931 of 7309 | 0 | 0 | 6681 | 0 | 0 | 250 | 0 |

## Buckets per pair set and side (primary rule)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 4 | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 2 | 15 | 2 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 7 | 0 | 13 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 4 | 15 | 4 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 71 | 0 | 0 | 675 | 0 | 0 | 104 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 23 | 792 | 0 | 0 | 36 | 131 | 0 | 0 |
| injected2 | leak | 237 | 0 | 0 | 1689 | 5 | 0 | 258 | 367 | 0 | 0 |
| injected2 | safe | 0 | 0 | 109 | 1951 | 0 | 0 | 129 | 367 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| nofence | leak | 0 | 4 | 0 | 13 | 0 | 1 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 10 | 4 | 0 | 0 | 0 | 4 | 0 |
| nofence_pool2 | leak | 0 | 7 | 0 | 20 | 0 | 6 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 2 | 20 | 9 | 0 | 0 | 0 | 2 | 0 |
| variants | leak | 0 | 88 | 0 | 157 | 0 | 42 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 68 | 182 | 36 | 1 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 133 | 0 | 239 | 0 | 39 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 99 | 258 | 54 | 0 | 0 | 0 | 0 | 0 |

## Pairs

| set | verified pairs | not verified |
|---|---|---|
| counterfactual | 2 | 17 |
| counterfactual_pool2 | 3 | 20 |
| injected | 23 | 959 |
| injected2 | 88 | 2468 |
| linux | 0 | 105 |
| linux_arm64 | 0 | 85 |
| nofence | 0 | 18 |
| nofence_pool2 | 2 | 31 |
| variants | 58 | 229 |
| variants_pool2 | 87 | 324 |

## Transition from old label

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 3372 | 0 | 1147 |
| primary | safe | 0 | 3550 | 969 |
| unanimous | leak | 0 | 0 | 4519 |
| unanimous | safe | 0 | 0 | 4519 |
| hardware_decides | leak | 1009 | 5 | 3505 |
| hardware_decides | safe | 0 | 915 | 3604 |
| leak_hw_safe_symbolic | leak | 1009 | 0 | 3510 |
| leak_hw_safe_symbolic | safe | 0 | 3216 | 1303 |
| majority | leak | 3228 | 0 | 1291 |
| majority | safe | 1 | 3408 | 1110 |
| any_model_leak | leak | 3785 | 0 | 734 |
| any_model_leak | safe | 110 | 3715 | 694 |

## Pairwise agreement (co-adjudicated programs only)

| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|---|
| harness / spectector | 364 | 0.986 (0.973–0.997) | 0.971 (0.942–0.994) | 0.974 (0.949–0.995) | 227 | 0 | 5 | 132 |
| harness / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |
| spectector / revizor | 212 | 0.764 (0.708–0.821) | 0.546 (0.448–0.640) | 0.536 (0.421–0.647) | 95 | 50 | 0 | 67 |

Krippendorff's alpha (nominal, secondary): 0.800

## Flaky split distribution (Revizor, k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 1 · 4/10: 1 · 5/10: 0 · 6/10: 2 · 7/10: 5 · 8/10: 4 · 9/10: 23

## Disagreements: 55 programs

Each is read by hand and put in one category (tool blind spot, translation error, flake, genuine boundary case) in `disagreements.jsonl`, without seeing any detector's prediction.

## Separately judged PHT samples (Kocher, conformance suite, FastSpec)

| role | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|
| negative | 0 | 0 | 23 | 41 | 2 | 0 | 0 | 0 | 2 | 0 |
| positive | 23 | 1 | 0 | 38 | 0 | 2 | 0 | 0 | 1 | 0 |
| sample | 26 | 0 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |

## Controls and the rejection test (amendment 2026-12-08, second)

| class | role | ok | missed | uncovered | false leak |
|---|---|---|---|---|---|
| PHT | negative | 68 | 0 | 0 | 0 |
| PHT | positive | 24 | 0 | 41 | 0 |

Verified share of audited V1 programs and samples: 546 of 7377.
**Primary rule REJECTED.** verified set 7.4% of audited V1 samples (< 10%)
Demoted classes: none.

Spectector default-policy false alarms (ticket "Spectector judge amendments"): 2 of 62 negative controls it voted on are model leak (conformance/R-3, conformance/W-1).

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | 76.4% of 212
| Spectector abstain share on `pairs_hw` | ≥ 30% | 429 of 661 |
| Current "V4" rows verified as true store bypass | 0 | not in this round (PHT) |
| Safe twins with an interior fence verified safe | ≥ 90% | 105 of 585 |
| Flaky share | < 5% | 36 of 661 Revizor programs |

## hw-rewrites@1 + hw-flags@1 (amendment 2026-12-18, second)

Gate: Unicorn 637 of 637 forms equivalent; mutation caught on 110 of 129 mutated forms (every family); Spectector probes 73 of 73 as expected, regression 19 of 19.

### Pass on the in-scope programs

| scope | status | programs |
|---|---|---|
| flag_abstain_r5 | ready | 65 |
| flag_abstain_r5 | rewrite_abstain | 75 |
| judged_r5 | ready | 168 |
| judged_r5 | rewrite_abstain | 31 |

### Spectector on the rewritten programs

Run: 233 programs, twice each. Verdicts: model_leak 165, safe 68.
Programs judged: 233 of 664 (round 5: 199).

Window: instructions added median 104 (max 193); longest muAsm path from a branch after the rewrite median 108, max 196 (window 200).

### Verdict transitions, programs run in round 6 (round 5 -> round 6)

| round 5 | round 6 | programs |
|---|---|---|
| abstain | leak | 48 |
| abstain | safe | 17 |
| leak | leak | 93 |
| safe | leak | 24 |
| safe | safe | 51 |

### Spectector / Revizor agreement by stratum (pair sides, co-adjudicated)

| stratum | n | raw (95% CI) | kappa (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|
| all V1 hardware sides | 527 | 0.793 (0.759–0.829) | 0.597 (0.538–0.662) | 243 | 109 | 0 | 175 |
| run in round 6 | 527 | 0.793 (0.759–0.829) | 0.597 (0.538–0.662) | 243 | 109 | 0 | 175 |
| run in round 6, judged in round 5 | 387 | 0.798 (0.757–0.837) | 0.607 (0.534–0.675) | 179 | 78 | 0 | 130 |
| run in round 6, newly readable | 140 | 0.779 (0.707–0.843) | 0.570 (0.449–0.686) | 64 | 31 | 0 | 45 |
| run in round 6, dropped lock | 433 | 0.790 (0.751–0.829) | 0.590 (0.523–0.660) | 200 | 91 | 0 | 142 |
| run in round 6, no lock | 94 | 0.809 (0.723–0.883) | 0.626 (0.481–0.767) | 43 | 18 | 0 | 33 |
| run in round 6, longest path < 100 | 225 | 0.782 (0.729–0.831) | 0.574 (0.481–0.668) | 106 | 49 | 0 | 70 |
| run in round 6, longest path >= 100 | 302 | 0.801 (0.755–0.844) | 0.614 (0.532–0.691) | 137 | 60 | 0 | 105 |
| run in round 6, a fixed jcc | 454 | 0.802 (0.764–0.837) | 0.611 (0.543–0.676) | 215 | 90 | 0 | 149 |
| run in round 6, no fixed jcc | 73 | 0.740 (0.630–0.836) | 0.512 (0.348–0.680) | 28 | 19 | 0 | 26 |
| run in round 6, fixed carry (adc/sbb) | 449 | 0.797 (0.759–0.835) | 0.603 (0.535–0.673) | 210 | 91 | 0 | 148 |
| not in round 6 scope (round 5 rows) | 0 | – | – | 0 | 0 | 0 | 0 |
| sensitivity: unrepaired keep round 5 verdicts | 601 | 0.795 (0.762–0.827) | 0.601 (0.542–0.659) | 278 | 123 | 0 | 200 |

### Predictions (amendment 2026-12-18, second, item 9)

| prediction | result | |
|---|---|---|
| judged ≥ 90% of programs run; none flaky | 233 of 233 judged, 0 flaky | met |
| raw agreement ≥ 85%, all sides | 0.793 (n 527) | **missed** |
| raw agreement ≥ 85%, round 6 stratum | 0.793 (n 527) | **missed** |
| ≥ 75% of round 5 'Spectector safe, Revizor leak' sides (programs run) become agreements | 47 of 47 | met |
| < 10% of round 5 agreeing sides (programs run) become disagreements | 16 of 278 | met |
| 'Spectector leak, Revizor safe' sides mostly carry lock / fence-before-branch / shifted | 107 of 109 | met |

Leak/safe sides by static category (computed, not hand-read): dropped lock+fence before branch+shifted 69, dropped lock 22, fence before branch+shifted 16, none 2.

