# PHT verified set after round 6: freeze and post hoc re-score

Ticket "Freeze and re-score the PHT verified set". The freeze uses round 6's inputs and the unchanged primary rule; the re-score applies amendment 2026-12-17 (second), items 1-4, to the frozen set. **Post hoc and exploratory**: round 6's primary-rule result (`oracle/audit/results/pht_round6/`) stands as reported. Hard negatives are not run (they need their own amendment).

Frozen set: `oracle/audit/frozen/pht_r6/` (verified_set.jsonl, verified_samples.jsonl, manifest.json with input sha256s), built from commit `264cea39dd`.

Round 6's 50 disagreeing hardware programs (all Spectector model leak, Revizor safe) are frozen **uncategorised** (owner, 2026-12-18): `oracle/audit/results/pht_round6/disagreements.jsonl`, `category: null`. They are disagreements, never in the verified set.

## Verified share per variant

| variant | verified | share | rejection test |
|---|---|---|---|
| (a) as frozen (round 6) | 546 of 7377 | 7.4% | REJECTED: verified set 7.4% of audited V1 samples (< 10%) |
| (b) item 1: label source out of the quorum | 414 of 7377 | 5.6% | REJECTED: verified set 5.6% of audited V1 samples (< 10%) |
| (c) item 3: planted-pointer leak -> model_leak | 546 of 7377 | 7.4% | REJECTED: verified set 7.4% of audited V1 samples (< 10%) |
| (d) items 1 and 3 | 188 of 7377 | 2.5% | REJECTED: verified set 2.5% of audited V1 samples (< 10%) |
| (e) item 4: degenerate-branch label errors leave the verified set | 546 of 7377 | 7.4% | REJECTED: verified set 7.4% of audited V1 samples (< 10%) |
| (f) items 1, 3 and 4 (sceptical score) | 188 of 7377 | 2.5% | REJECTED: verified set 2.5% of audited V1 samples (< 10%) |

## Verified pairs per set

| set | (a) | (b) | (c) | (d) | (e) | (f) |
|---|---|---|---|---|---|---|
| counterfactual | 2 | 2 | 2 | 2 | 2 | 2 |
| counterfactual_pool2 | 3 | 3 | 3 | 3 | 3 | 3 |
| injected | 23 | 0 | 23 | 0 | 23 | 0 |
| injected2 | 88 | 0 | 88 | 0 | 88 | 0 |
| linux | 0 | 0 | 0 | 0 | 0 | 0 |
| linux_arm64 | 0 | 0 | 0 | 0 | 0 | 0 |
| nofence | 0 | 0 | 0 | 0 | 0 | 0 |
| nofence_pool2 | 2 | 2 | 2 | 2 | 2 | 2 |
| variants | 58 | 58 | 58 | 58 | 58 | 58 |
| variants_pool2 | 87 | 87 | 87 | 87 | 87 | 87 |
| total | 263 | 152 | 263 | 152 | 263 | 152 |

## Buckets per set and side, (a) as frozen (round 6)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier | label_error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 4 | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 2 | 15 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 7 | 0 | 13 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 4 | 15 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 71 | 0 | 0 | 675 | 0 | 0 | 104 | 132 | 0 | 0 | 0 |
| injected | safe | 0 | 0 | 23 | 792 | 0 | 0 | 36 | 131 | 0 | 0 | 0 |
| injected2 | leak | 237 | 0 | 0 | 1689 | 5 | 0 | 258 | 367 | 0 | 0 | 0 |
| injected2 | safe | 0 | 0 | 109 | 1951 | 0 | 0 | 129 | 367 | 0 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 | 0 |
| nofence | leak | 0 | 4 | 0 | 13 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 10 | 4 | 0 | 0 | 0 | 4 | 0 | 0 |
| nofence_pool2 | leak | 0 | 7 | 0 | 20 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 2 | 20 | 9 | 0 | 0 | 0 | 2 | 0 | 0 |
| variants | leak | 0 | 88 | 0 | 157 | 0 | 42 | 0 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 68 | 182 | 36 | 1 | 0 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 133 | 0 | 239 | 0 | 39 | 0 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 99 | 258 | 54 | 0 | 0 | 0 | 0 | 0 | 0 |

## Buckets per set and side, (f) items 1, 3 and 4 (sceptical score)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier | label_error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 4 | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 2 | 15 | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 7 | 0 | 13 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 4 | 15 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 0 | 0 | 0 | 71 | 0 | 0 | 104 | 0 | 807 | 0 | 0 |
| injected | safe | 0 | 0 | 0 | 23 | 0 | 0 | 36 | 0 | 923 | 0 | 0 |
| injected2 | leak | 0 | 0 | 0 | 242 | 0 | 0 | 258 | 0 | 2056 | 0 | 0 |
| injected2 | safe | 0 | 0 | 0 | 109 | 0 | 0 | 129 | 0 | 2318 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 | 0 |
| nofence | leak | 0 | 4 | 0 | 13 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 0 | 10 | 4 | 0 | 0 | 0 | 4 | 0 | 0 |
| nofence_pool2 | leak | 0 | 7 | 0 | 20 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 2 | 20 | 9 | 0 | 0 | 0 | 2 | 0 | 0 |
| variants | leak | 0 | 88 | 0 | 157 | 0 | 42 | 0 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 68 | 182 | 36 | 1 | 0 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 133 | 0 | 239 | 0 | 39 | 0 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 99 | 258 | 54 | 0 | 0 | 0 | 0 | 0 | 0 |

Degenerate-branch label errors (round 4 control, carried over): 263 sides; in round 6's verified set: 0.

## Item 2: agreement with cluster bootstrap

10,000 resamples of whole clusters, seed 20261217. Core clusters: programs sharing an injected core (70 programs with several cores join them); hardware programs are their own cluster. Group clusters: as core clusters, but hardware programs cluster by Revizor violation group (all variants of one violation; not pre-registered).

| verifiers | n | raw | naive CI | core clusters | core CI | group clusters | group CI | kappa | naive CI | core CI | group CI |
|---|---|---|---|---|---|---|---|---|---|---|---|
| harness / spectector | 364 | 0.986 | 0.973–0.997 | 15 | 0.974–0.997 | 15 | 0.974–0.997 | 0.971 | 0.942–0.994 | 0.945–0.993 | 0.945–0.993 |
| spectector / revizor | 212 | 0.764 | 0.703–0.821 | 212 | 0.708–0.821 | 33 | 0.730–0.794 | 0.546 | 0.450–0.642 | 0.450–0.643 | 0.492–0.597 |
