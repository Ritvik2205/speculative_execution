# Cross-tool agreement audit, round 3: PHT (Revizor inputs made secret for Spectector)

Type: task
Status: closed
Blocked by: 47
Label: wayfinder:task
Map: ../map.md

## Question

With Revizor's inputs (registers `rax rbx rcx rdx rsi rdi`, flags, sandbox memory) made secret for upstream Spectector (prereg amendment 2026-12-13), does Spectector agree with Revizor on the V1 hardware programs it can judge?

## Answer

Yes, mostly: 10 of 12 co-judged programs agree (83.3%, CI 58–100%; kappa 0.68, Krippendorff's alpha 0.68), up from 7 of 12 (kappa 0.06) in round 2. The §7 prediction (≥ 85%) still misses, by one program. The primary rule is still rejected (verified 36 of 7,377, 0.5%).

- **Prologue** (`oracle/translate/revizor_inputs.py`, `revizor-inputs@1`): loads the 6 input registers from a secret memory region and sets Spectector's flag state (`c1`, `c2`) from two secret words. Inputs per Revizor df67198 source; `rsp rbp r14` stay public (fixed by Revizor).
- **Gate passed 6/6** before any program ran (`oracle/translate/results/revizor_inputs_gate.jsonl`). Without the prologue the register and flag probes come back safe: the round 2 blind spot, reproduced on purpose.
- **Coverage unchanged:** 14 of 664 judged (650 abstain). No `lock` rewrite: it changes machine code, the translation layer refuses it.

Programs whose Spectector verdict changed from round 2 (all safe → leak; none the other way):

| program | group | variant | Revizor | why |
|---|---|---|---|---|
| a94292133ac4d197 | 195241 | cf_nofence_non | leak | register-rooted leak, now visible |
| f82ebc11609ff665 | 195241 | v1_fallthrough | leak | same |
| 56fd14a3464bb879 | 195241 | entry | leak | same |
| 4b8d2d919b202fd9 | 195241 | tail | leak | same |
| 4ad8d4f7ddceea60 | 195241 | shifted | safe | new disagreement, see below |

Disagreements (`oracle/audit/results/pht_round3/disagreements.jsonl`), 2, both **genuine boundary case**, the pre-registered speculation-window difference:

- 182312 `shifted`: unchanged from round 2.
- 195241 `shifted`: new. `lfence` directly before `jg`; hardware 0 of 10 replays; Spectector's default window still reaches a load indexed by input `rcx`. Round 2 hid it behind the blind spot.

So the 4 round 2 blind-spot disagreements are gone, and what remains is one known, pre-registered model difference: both `shifted` variants put a fence right before the branch, which the hardware treats as near-zero speculation and Spectector does not. Spectector's verdicts on Revizor programs now mean what the amendment says; the remaining limit is coverage (14 of 664).

Report: `oracle/audit/results/pht_round3/report.md`. Inputs: `oracle/audit/inputs/{hw_spectector_r3,spectector_round3,pht_samples_round3}.jsonl` (samples identical to round 2: the 3 Revizor controls still abstain on lost `cmovno`/`sets`/`cmovo`).
