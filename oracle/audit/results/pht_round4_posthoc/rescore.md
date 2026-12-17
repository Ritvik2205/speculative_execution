# PHT round 4: post hoc analyses (items 1-3)

Amendment 2026-12-17 (second) of `docs/prereg/2026-11-30-agreement-rules.md`. **Post hoc and exploratory**: reported beside round 4 (`oracle/audit/results/pht_round4/`), never instead of it. Round 4's primary-rule result stands as reported.

Variants: (a) round 4 as is; (b) item 1: Spectector out of the vote on injected, injected2; (c) item 3: planted-pointer leak -> model_leak; (d) items 1 and 3.

Item 1 removes Spectector, the source of the labels of `injected` and `injected2` (`label_source: spectector_tainted`), from the vote on those sets' programs only. Item 3 maps the planted-pointer front end's `leak` (harness verdicts flagged `planted_pointer`) to `model_leak`, so it no longer reaches tier A alone. The separately judged samples and controls carry neither (no injected set, no planted-pointer verdict) and are the same in every variant.

## Verified share and rejection test

| variant | verified of audited V1 programs and samples | share | rejection test |
|---|---|---|---|
| (a) | 394 of 7377 | 5.3% | REJECTED: verified set 5.3% of audited V1 samples (< 10%) |
| (b) | 262 of 7377 | 3.6% | REJECTED: verified set 3.6% of audited V1 samples (< 10%) |
| (c) | 394 of 7377 | 5.3% | REJECTED: verified set 5.3% of audited V1 samples (< 10%) |
| (d) | 36 of 7377 | 0.5% | REJECTED: verified set 0.5% of audited V1 samples (< 10%) |

## Verified pairs per set

| set | (a) | (b) | (c) | (d) |
|---|---|---|---|---|
| counterfactual | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | 0 | 0 | 0 | 0 |
| injected | 23 | 0 | 23 | 0 |
| injected2 | 88 | 0 | 88 | 0 |
| linux | 0 | 0 | 0 | 0 |
| linux_arm64 | 0 | 0 | 0 | 0 |
| nofence | 0 | 0 | 0 | 0 |
| nofence_pool2 | 1 | 1 | 1 | 1 |
| variants | 2 | 2 | 2 | 2 |
| variants_pool2 | 6 | 6 | 6 | 6 |
| total | 120 | 9 | 120 | 9 |

## Buckets per pair set and side, variant (a): round 4 as is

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

## Buckets per pair set and side, variant (b): item 1: Spectector out of the vote on injected, injected2

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 71 | 0 | 0 | 0 | 0 | 0 | 104 | 0 | 807 | 0 |
| injected | safe | 0 | 0 | 0 | 23 | 0 | 0 | 36 | 0 | 923 | 0 |
| injected2 | leak | 237 | 0 | 0 | 5 | 0 | 0 | 258 | 0 | 2056 | 0 |
| injected2 | safe | 0 | 0 | 0 | 109 | 0 | 0 | 129 | 0 | 2318 | 0 |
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

## Buckets per pair set and side, variant (c): item 3: planted-pointer leak -> model_leak

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 0 | 71 | 0 | 675 | 0 | 0 | 104 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 23 | 792 | 0 | 0 | 36 | 131 | 0 | 0 |
| injected2 | leak | 0 | 237 | 0 | 1689 | 5 | 0 | 258 | 367 | 0 | 0 |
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

## Buckets per pair set and side, variant (d): items 1 and 3

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 0 | 0 | 20 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 0 | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 0 | 0 | 0 | 71 | 0 | 0 | 104 | 0 | 807 | 0 |
| injected | safe | 0 | 0 | 0 | 23 | 0 | 0 | 36 | 0 | 923 | 0 |
| injected2 | leak | 0 | 0 | 0 | 242 | 0 | 0 | 258 | 0 | 2056 | 0 |
| injected2 | safe | 0 | 0 | 0 | 109 | 0 | 0 | 129 | 0 | 2318 | 0 |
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

## Item 2: pairwise agreement with a cluster bootstrap

Co-adjudicated programs of round 4 (variant a; items 1 and 3 change no verifier's leak/safe reduction). Cluster = programs sharing an injected core (`core` of the V1 pair records in the non-renamed injected pair files); a program without a core is its own cluster; a program on pairs with different cores (70 programs) joins those cores into one cluster. Cluster CI: 10,000 resamples of whole clusters, seed 20261217, percentile 2.5/97.5. Naive CI: as printed in round 4's report (per-program bootstrap, `stats.bootstrap`, 2,000 resamples, seed 20261208).

| verifiers | n | clusters (programs with a core) | raw | naive CI | cluster CI | Cohen's kappa | naive CI | cluster CI | Gwet's AC1 | naive CI | cluster CI |
|---|---|---|---|---|---|---|---|---|---|---|---|
| harness / spectector | 364 | 15 (364) | 0.986 | 0.973–0.997 | 0.974–0.997 | 0.971 | 0.942–0.994 | 0.945–0.993 | 0.974 | 0.949–0.995 | 0.951–0.994 |
| spectector / revizor | 12 | 12 (0) | 0.833 | 0.583–1.000 | 0.583–1.000 | 0.676 | 0.250–1.000 | 0.250–1.000 | 0.667 | 0.216–1.000 | 0.216–1.000 |
