# Exact flag rewrites for Spectector (PHT round 6)

Type: task
Status: resolved
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Spectector's front end mis-models CF/OF and the flags of `neg`/`and`/`or`/`inc`/`dec`/`not`/`adc` ("Spectector flag translation fault"). Does a translation-layer rule set `hw-flags@1` (restate each x86 flag condition exactly before its reader, derived from x86 semantics only; gate: Unicorn equivalence per form, leak/fence/off-path probe triads with expected verdicts committed first, the 19 flag-fault probes as regression) let Spectector judge the V1 hardware programs faithfully, and what is its agreement with Revizor as PHT round 6 under an amendment written before any verdict? Scope at most: 199 judged round 5 programs plus those whose rewrite abstained on a later flag read (107 sites); injected sides 109 + 118. Needs owner go-ahead.

Input: `oracle/translate/flag_fault/results/census.md` (fix sketch and size).

Owner go-ahead (2026-12-18): build hw-flags@1 and run PHT round 6 on the Mac.

## Answer

PHT round 6 ran (commits fb0d1727a probes first, 75251ae3d code + gate + amendment 2026-12-18 (second), results in the commit holding this answer; report `oracle/audit/results/pht_round6/`). read_by: agent (Claude), 2026-12-18; disagreements not yet read by a person.

- **hw-flags@1** (`oracle/translate/flags.py`, composed with hw-rewrites@1): x86 flags kept in r15, each mis-modelled condition restated as `cmpq $0` before its reader; closure over inserted blocks; census model rerun on the output. Gate: Unicorn 637/637 forms, mutation caught in every family, Spectector probes 73/73, ticket 50 regression 19/19; 233 of 339 in-scope programs ready, all Unicorn-equivalent on recorded inputs.
- **Scope decision (agent's, in the amendment):** tier B conditions (overflow anywhere, parity on cmov/set) abstain, honouring round 5 item 9; 64 programs. Also abstain: `mul`/`imul` 24, window 14, `loopne` 4. The 31 round-5-judged programs among them abstain in round 6 ("flag fault not repaired"); sensitivity keeping their round 5 verdicts: 79.5%, same picture.
- **Result:** 233/233 judged, 0 flaky (165 model leak, 68 safe). Agreement with Revizor 79.3% of 527 co-adjudicated pair sides (kappa 0.60; round 5 72.7%, kappa 0.46). **"Spectector safe, Revizor leak" went from 47 sides to 0**: all 47 flipped to agreement (24 programs safe → leak), confirming the flag fault as their cause. 16 of 278 previously agreeing sides now disagree.
- **All 50 disagreeing programs (109 sides) are "Spectector model leak, Revizor safe"**: 31 `shifted`, 13 `cf_nofence_ess`, 3 `entry`, 3 `cf_nonleak` variants. Static flags (program-level, loose): dropped `lock` in 91 of 109 sides, lfence directly before some branch in 85. Not hand-read; `disagreements.jsonl` has `category: null`.
- **Predictions:** judged ≥ 90%, no flake: met; agreement ≥ 85%: **missed** (79.3%); ≥ 75% of round 5 safe/leak flip: met (47/47); < 10% of agreements break: met (16/278); leak/safe mostly lock/fence/shifted: met (107/109, loose static test).
- Verified share 546 of 7,377 (7.4%, was 5.3%); primary rule still rejected (expected, amendment item 11). Agreement 79.3% is below round 5's 83% tier B bar; tier B still needs its own amendment and this round does not decide it.
- **Implication for the freeze (ticket 52):** remaining disagreement is one-sided over-approximation by Spectector (speculation window vs fence-before-branch / shifted variants, dropped lock), not missed leaks. Window inflation stratum (longest path ≥ 100) agrees no worse (80.1%) than < 100 (78.2%).
