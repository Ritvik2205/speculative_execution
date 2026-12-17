# Cross-tool agreement audit, round 4: PHT

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `2307bd5defca0f0f5580ff2b9301dc8281ea0c49`; audit code at `ae3d58388d6f54c7fc62f1ab2ed15f49e5243c92` (dirty files: 0).
Revizor top-up phase reported: b.

## Coverage

| verifier | programs with a verdict | leak | model_leak | safe | abstain | unrunnable | broken | flaky |
|---|---|---|---|---|---|---|---|---|
| revizor | 661 of 7309 | 0 | 285 | 333 | 0 | 7 | 0 | 36 |
| spectector | 6931 of 7309 | 0 | 2421 | 2972 | 647 | 891 | 0 | 0 |
| harness | 606 of 7309 | 227 | 0 | 137 | 22 | 0 | 220 | 0 |
| broken_check | 6931 of 7309 | 0 | 0 | 6681 | 0 | 0 | 250 | 0 |

## Buckets per pair set and side (primary rule)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 71 | 0 | 0 | 675 | 0 | 0 | 104 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 23 | 792 | 0 | 0 | 36 | 131 | 0 | 0 |
| injected2 | leak | 237 | 0 | 0 | 1689 | 5 | 0 | 258 | 367 | 0 | 0 |
| injected2 | safe | 0 | 0 | 109 | 1951 | 0 | 0 | 129 | 367 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| nofence | leak | 0 | 0 | 0 | 17 | 0 | 1 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 13 | 0 | 0 | 0 | 0 | 5 | 0 |
| nofence_pool2 | leak | 0 | 1 | 0 | 26 | 0 | 6 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 1 | 30 | 0 | 0 | 0 | 0 | 2 | 0 |
| variants | leak | 0 | 3 | 0 | 242 | 0 | 42 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 6 | 277 | 3 | 1 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 9 | 0 | 363 | 0 | 39 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 6 | 402 | 3 | 0 | 0 | 0 | 0 | 0 |

## Pairs

| set | verified pairs | not verified |
|---|---|---|
| counterfactual | 0 | 19 |
| counterfactual_pool2 | 0 | 23 |
| injected | 23 | 959 |
| injected2 | 88 | 2468 |
| linux | 0 | 105 |
| linux_arm64 | 0 | 85 |
| nofence | 0 | 18 |
| nofence_pool2 | 1 | 32 |
| variants | 2 | 285 |
| variants_pool2 | 6 | 405 |

## Transition from old label

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 3372 | 0 | 1147 |
| primary | safe | 0 | 3652 | 867 |
| unanimous | leak | 0 | 0 | 4519 |
| unanimous | safe | 0 | 0 | 4519 |
| hardware_decides | leak | 1009 | 5 | 3505 |
| hardware_decides | safe | 0 | 915 | 3604 |
| leak_hw_safe_symbolic | leak | 1009 | 0 | 3510 |
| leak_hw_safe_symbolic | safe | 0 | 3053 | 1466 |
| majority | leak | 3418 | 0 | 1101 |
| majority | safe | 0 | 3672 | 847 |
| any_model_leak | leak | 3745 | 0 | 774 |
| any_model_leak | safe | 6 | 3817 | 696 |

## Pairwise agreement (co-adjudicated programs only)

| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|---|
| harness / spectector | 364 | 0.986 (0.973–0.997) | 0.971 (0.942–0.994) | 0.974 (0.949–0.995) | 227 | 0 | 5 | 132 |
| harness / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |
| spectector / revizor | 12 | 0.833 (0.583–1.000) | 0.676 (0.250–1.000) | 0.667 (0.216–1.000) | 5 | 2 | 0 | 5 |

Krippendorff's alpha (nominal, secondary): 0.960

## Flaky split distribution (Revizor, k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 1 · 4/10: 1 · 5/10: 0 · 6/10: 2 · 7/10: 5 · 8/10: 4 · 9/10: 23

## Disagreements: 7 programs

Each is read by hand and put in one category (tool blind spot, translation error, flake, genuine boundary case) in `disagreements.jsonl`, without seeing any detector's prediction.

## Separately judged PHT samples (Kocher, conformance suite, FastSpec)

| role | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|
| negative | 0 | 0 | 22 | 42 | 2 | 0 | 0 | 0 | 2 | 0 |
| positive | 23 | 0 | 0 | 39 | 0 | 2 | 0 | 0 | 1 | 0 |
| sample | 26 | 0 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |

## Controls and the rejection test (amendment 2026-12-08, second)

| class | role | ok | missed | uncovered | false leak |
|---|---|---|---|---|---|
| PHT | negative | 68 | 0 | 0 | 0 |
| PHT | positive | 23 | 0 | 42 | 0 |

Verified share of audited V1 programs and samples: 394 of 7377.
**Primary rule REJECTED.** verified set 5.3% of audited V1 samples (< 10%)
Demoted classes: none.

Spectector default-policy false alarms (ticket "Spectector judge amendments"): 2 of 61 negative controls it voted on are model leak (conformance/R-3, conformance/W-1).

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | 83.3% of 12
| Spectector abstain share on `pairs_hw` | ≥ 30% | 647 of 661 |
| Current "V4" rows verified as true store bypass | 0 | not in this round (PHT) |
| Safe twins with an interior fence verified safe | ≥ 90% | 29 of 585 |
| Flaky share | < 5% | 36 of 661 Revizor programs |

## Planted-pointer front end (amendment 2026-12-13, second, item 8)

Run `run_261217_152924` (amendment 2026-12-17: the first run is void). Its program verdicts vote as `harness`; the store transmit kind failed its gate, so store-transmit programs have no harness vote.

### Lift coverage (6270 injected programs)

| outcome | programs |
|---|---|
| abstain: no cache transmit | 2841 |
| abstain: architectural run | 962 |
| wrappable, load transmit | 606 |
| abstain: alphabet too small | 511 |
| abstain: does not assemble | 495 |
| wrappable, store transmit | 459 |
| abstain: Intel APX | 396 |

### Same-boot positive controls

| kind | control | start | end |
|---|---|---|---|
| load | pointer/pos_load_chase | leak | leak |
| store | pointer/pos_store_chase | no_recovery | no_recovery |

### Gate (controls)

| control | kind | expected | test 2 | test 1 | verdict | as expected |
|---|---|---|---|---|---|---|
| pointer/broken_arch_read | load | broken | leak | broken | broken | yes |
| pointer/neg_fenced_load_byte8 | load | safe | no_recovery | not_broken | safe | yes |
| pointer/neg_fenced_load_chase | load | safe | no_recovery | not_broken | safe | yes |
| pointer/neg_fenced_store_chase | store | safe | no_recovery | not_broken | abstain | yes |
| pointer/pos_load_byte8 | load | leak | leak | not_broken | leak | yes |
| pointer/pos_load_chase | load | leak | leak | not_broken | leak | yes |
| pointer/pos_store_chase | store | leak | no_recovery | not_broken | abstain | NO |
| pointer/neg_no_deref | – | – | – | – | not run (no cache transmit) | yes (no recovery possible) |

Gate per transmit kind: load PASSED, store FAILED
