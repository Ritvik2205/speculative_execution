# Cross-tool agreement audit, round 5: PHT

Pre-registration: `docs/prereg/2026-11-30-agreement-rules.md` at commit `4577b68e6f8e903f7be5fbae74b8204dad99c8da`; audit code at `4577b68e6f8e903f7be5fbae74b8204dad99c8da` (dirty files: 3).
Revizor top-up phase reported: b.

## Coverage

| verifier | programs with a verdict | leak | model_leak | safe | abstain | unrunnable | broken | flaky |
|---|---|---|---|---|---|---|---|---|
| revizor | 661 of 7309 | 0 | 285 | 333 | 0 | 7 | 0 | 36 |
| spectector | 6931 of 7309 | 0 | 2525 | 3052 | 463 | 891 | 0 | 0 |
| harness | 606 of 7309 | 227 | 0 | 137 | 22 | 0 | 220 | 0 |
| broken_check | 6931 of 7309 | 0 | 0 | 6681 | 0 | 0 | 250 | 0 |

## Buckets per pair set and side (primary rule)

| set | side | verified_leak | verified_model_leak | verified_safe | single_verifier | disagreement | flaky | broken | unrunnable | all_abstain | no_verifier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| counterfactual | leak | 0 | 1 | 0 | 17 | 1 | 0 | 0 | 0 | 0 | 0 |
| counterfactual | safe | 0 | 0 | 2 | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | leak | 0 | 6 | 0 | 14 | 0 | 3 | 0 | 0 | 0 | 0 |
| counterfactual_pool2 | safe | 0 | 0 | 2 | 17 | 4 | 0 | 0 | 0 | 0 | 0 |
| injected | leak | 71 | 0 | 0 | 675 | 0 | 0 | 104 | 132 | 0 | 0 |
| injected | safe | 0 | 0 | 23 | 792 | 0 | 0 | 36 | 131 | 0 | 0 |
| injected2 | leak | 237 | 0 | 0 | 1689 | 5 | 0 | 258 | 367 | 0 | 0 |
| injected2 | safe | 0 | 0 | 109 | 1951 | 0 | 0 | 129 | 367 | 0 | 0 |
| linux | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 105 | 0 |
| linux_arm64 | leak | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| linux_arm64 | safe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 85 | 0 |
| nofence | leak | 0 | 2 | 0 | 14 | 1 | 1 | 0 | 0 | 0 | 0 |
| nofence | safe | 0 | 0 | 1 | 11 | 2 | 0 | 0 | 0 | 4 | 0 |
| nofence_pool2 | leak | 0 | 8 | 0 | 19 | 0 | 6 | 0 | 0 | 0 | 0 |
| nofence_pool2 | safe | 0 | 0 | 3 | 23 | 5 | 0 | 0 | 0 | 2 | 0 |
| variants | leak | 0 | 52 | 0 | 166 | 27 | 42 | 0 | 0 | 0 | 0 |
| variants | safe | 0 | 0 | 71 | 191 | 24 | 1 | 0 | 0 | 0 | 0 |
| variants_pool2 | leak | 0 | 98 | 0 | 256 | 18 | 39 | 0 | 0 | 0 | 0 |
| variants_pool2 | safe | 0 | 0 | 92 | 278 | 41 | 0 | 0 | 0 | 0 | 0 |

## Pairs

| set | verified pairs | not verified |
|---|---|---|
| counterfactual | 1 | 18 |
| counterfactual_pool2 | 2 | 21 |
| injected | 23 | 959 |
| injected2 | 88 | 2468 |
| linux | 0 | 105 |
| linux_arm64 | 0 | 85 |
| nofence | 0 | 18 |
| nofence_pool2 | 2 | 31 |
| variants | 34 | 253 |
| variants_pool2 | 64 | 347 |

## Transition from old label

| rule | old | new: leak | new: safe | new: none |
|---|---|---|---|---|
| primary | leak | 3325 | 0 | 1194 |
| primary | safe | 0 | 3583 | 936 |
| unanimous | leak | 0 | 0 | 4519 |
| unanimous | safe | 0 | 0 | 4519 |
| hardware_decides | leak | 1009 | 5 | 3505 |
| hardware_decides | safe | 0 | 915 | 3604 |
| leak_hw_safe_symbolic | leak | 962 | 1 | 3556 |
| leak_hw_safe_symbolic | safe | 0 | 3212 | 1307 |
| majority | leak | 3247 | 1 | 1271 |
| majority | safe | 1 | 3445 | 1073 |
| any_model_leak | leak | 3775 | 1 | 743 |
| any_model_leak | safe | 77 | 3748 | 694 |

## Pairwise agreement (co-adjudicated programs only)

| verifiers | n | raw (95% CI) | Cohen's kappa (95% CI) | Gwet's AC1 (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|---|
| harness / spectector | 364 | 0.986 (0.973–0.997) | 0.971 (0.942–0.994) | 0.974 (0.950–0.995) | 227 | 0 | 5 | 132 |
| harness / revizor | 0 | – | – | – | 0 | 0 | 0 | 0 |
| spectector / revizor | 183 | 0.721 (0.656–0.787) | 0.447 (0.316–0.573) | 0.443 (0.312–0.574) | 66 | 34 | 17 | 66 |

Krippendorff's alpha (nominal, secondary): 0.789

## Flaky split distribution (Revizor, k of 10 replays violated)

1/10: 0 · 2/10: 0 · 3/10: 1 · 4/10: 1 · 5/10: 0 · 6/10: 2 · 7/10: 5 · 8/10: 4 · 9/10: 23

## Disagreements: 56 programs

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

Verified share of audited V1 programs and samples: 516 of 7377.
**Primary rule REJECTED.** verified set 7.0% of audited V1 samples (< 10%)
Demoted classes: none.

Spectector default-policy false alarms (ticket "Spectector judge amendments"): 2 of 62 negative controls it voted on are model leak (conformance/R-3, conformance/W-1).

## Predictions (section 7)

| quantity | prediction | measured |
|---|---|---|
| V1: Spectector and Revizor raw agreement, co-adjudicated | ≥ 85% | 72.1% of 183
| Spectector abstain share on `pairs_hw` | ≥ 30% | 463 of 661 |
| Current "V4" rows verified as true store bypass | 0 | not in this round (PHT) |
| Safe twins with an interior fence verified safe | ≥ 90% | 97 of 585 |
| Flaky share | < 5% | 36 of 661 Revizor programs |

## hw-rewrites@1 (amendment 2026-12-18)

Gate: Unicorn 279 of 279 instruction forms equivalent; Spectector probes 49 of 49 as expected (`oracle/translate/results/hw_rewrites_gate.jsonl`).

### Rewrite pass on the 664 programs

| status | programs |
|---|---|
| static_loss | 262 |
| ready | 195 |
| rewrite_abstain | 146 |
| unchanged | 56 |
| unicorn_mismatch | 5 |

Abstain reasons (sites; a program can have several):

| reason | sites |
|---|---|
| Spectector flag state read later | 107 |
| x86 flags read later: Z | 50 |
| x86 flags read later: OS | 8 |
| unexpected sets operand (%r14,%rdi) | 6 |
| unexpected setns operand (%r14,%rbx) | 6 |

### Spectector on the rewritten programs

Run: 195 programs, twice each (one container per program). Verdicts: model_leak 105, safe 80, abstain 10.
Programs judged (model leak or safe): 199 of 664 (round 3: 14); newly judged 185.
Pair sides with a Spectector verdict: 500 of 1582.

Window inflation (rewritten programs): instructions added median 20 (max 96); muAsm steps added median 34 (max 156); longest muAsm path from a branch after the rewrite median 51, max 190 (window 200).

### Spectector / Revizor agreement by stratum (pair sides, co-adjudicated)

| stratum | n | raw (95% CI) | kappa (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |
|---|---|---|---|---|---|---|---|
| all V1 hardware sides | 461 | 0.733 (0.694–0.774) | 0.468 (0.389–0.549) | 167 | 76 | 47 | 171 |
| not rewritten (round 3 verdicts) | 32 | 0.812 (0.688–0.938) | 0.638 (0.396–0.875) | 13 | 6 | 0 | 13 |
| rewritten (round 5) | 429 | 0.727 (0.685–0.767) | 0.456 (0.370–0.534) | 154 | 70 | 47 | 158 |
| rewritten, with a dropped lock | 367 | 0.714 (0.668–0.760) | 0.427 (0.335–0.517) | 124 | 58 | 47 | 138 |
| rewritten, no lock | 62 | 0.806 (0.710–0.903) | 0.617 (0.441–0.801) | 30 | 12 | 0 | 20 |
| all, excluding lock-bearing rewritten | 94 | 0.809 (0.723–0.883) | 0.626 (0.481–0.767) | 43 | 18 | 0 | 33 |
| rewritten with A1.bt | 329 | 0.763 (0.717–0.809) | 0.531 (0.442–0.620) | 135 | 58 | 20 | 116 |
| rewritten with A1.bsf | 139 | 0.755 (0.683–0.827) | 0.514 (0.374–0.653) | 58 | 25 | 9 | 47 |
| rewritten with A1.bswap | 25 | 0.800 (0.640–0.960) | 0.606 (0.309–0.911) | 12 | 5 | 0 | 8 |
| rewritten with A1.sets | 51 | 0.647 (0.529–0.765) | 0.285 (0.024–0.529) | 13 | 7 | 11 | 20 |
| rewritten with A1.sext.movs | 33 | 0.818 (0.667–0.939) | 0.645 (0.392–0.876) | 15 | 6 | 0 | 12 |
| rewritten with A1.sext.shift | 16 | 0.812 (0.625–1.000) | 0.636 (0.263–1.000) | 7 | 3 | 0 | 6 |
| rewritten with A1.jnp | 5 | 0.800 (0.400–1.000) | 0.545 (0.000–1.000) | 1 | 1 | 0 | 3 |

### Round 5 notes (written after the run)

Disagreements (`disagreements.jsonl`, 56 programs by key): 7 unchanged from round 4; 49 new, all on programs rewritten by hw-rewrites@1. Proposed categories, read by an agent (Claude) on 2026-12-18 from the listings and a pattern check, not yet reviewed by a person:

| category | new | direction |
|---|---|---|
| tool blind spot (Spectector flag model) | 17 | Spectector safe, Revizor model leak |
| genuine boundary case (`shifted`: lfence directly before the branch) | 20 | Spectector model leak, Revizor safe |
| known difference: dropped lock (locked RMW after the branch) | 8 | Spectector model leak, Revizor safe |
| genuine boundary case (other: lock only before the branch, or branch operands ready after an lfence) | 4 | Spectector model leak, Revizor safe |

The 17 "Spectector safe, Revizor model leak" programs all have a branch whose condition Spectector's translator gets wrong, a defect of the voter that the larger coverage exposed, not of the rewrite (the flag writer and the branch are original instructions):
- `neg` and `and` are not flag writers in Spectector (6 programs: `neg`/`jns`, `and`/`ja`), so the branch reads stale compare operands;
- every arithmetic flag write (`add`, `adc`, `sub`, ...) is translated as compare(result, 0), so a carry condition after it (`jae`, `jb`) is constant (11 programs: `add`/`adc`/`sub` then `jae`).
Spectector's sequential run then executes the leaking block as well, so the leak does not count as speculative. The same pattern is in 17 of 17 of these disagreements, 7 of 61 programs where both say leak and 25 of 61 where both say safe (rewritten, co-adjudicated, program level). Post hoc, not pre-registered: without the 52 programs with this pattern, rewritten-program agreement is 90 of 119 (75.6%), against 122 of 171 (71.3%) with them.

Ten of the 195 rewritten programs still abstain: the rewrite left a `div`/`idiv` or `loopne` that Spectector does not support (the static check only covers what the gas normaliser loses).

Predictions (amendment 2026-12-18, item 8) against measured:

| prediction | measured | met |
|---|---|---|
| Spectector judges ≥ 90% of the programs it runs | 185 of 195 (94.9%) | yes |
| No program flaky | 0 of 195 (both runs agree on every program) | yes |
| Spectector/Revizor raw agreement ≥ 85%, all co-adjudicated | 72.1% of 183 programs (kappa 0.447, 95% CI raw 0.656–0.787); 73.3% of 461 pair sides | no |
| same, rewritten stratum | 72.7% of 429 pair sides (programs: 71.3% of 171) | no |
| lock-bearing rewritten stratum no higher than lock-free | 71.4% (n 367 sides) vs 80.6% (n 62) | yes (direction) |
| "Spectector leak, Revizor safe" mostly dropped lock or `shifted`/fence-before-branch | 28 of 32 (20 `shifted`, 8 dropped lock) | yes |
| round 3's 14 judged programs unchanged | 14 of 14, not rerun | yes |

Tier B (item 9): the A0+A1 stratum agrees with Revizor at 72.7% (pair sides), under the 83% threshold, so tier B does not run as a separate group under that condition. Round 4's 83.3% was on 12 programs; round 5's 72.1% is on 183.
