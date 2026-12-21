# Lift Revizor cores into the PHT template

Type: task
Status: claimed
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Build the automatic lift that fits a Revizor V1 program or minimised core into the PHT gadget template: map the sandbox (`r14` base, main area) and Revizor's input registers onto the template's world and attacker index; remove only Revizor's own instrumentation (documented list); find the attack input by emulation, as `oracle/harness/pointer/lift.py` does; report "not wrappable" with a reason otherwise. Develop on the Mac against existing V1 violation programs (the 88 groups of ticket 54). Test on the i5 with the minimiser pilot's cores, with the null-body controls. The old Revizor adapter failed its gate (prereg 2026-12-05, second: 0–4% of processes recovered), so report how many lifted programs recover at 10/10. This also gives `shifted` pairs a possible hardware vote (ticket 56). Blocks the harness vote in "Second voters on minimised cores".

## Notes

### 2026-12-20: Mac lift of the 88 groups' `original` programs (emulator only, no hardware)

Code: `oracle/harness/pointer/lift_revizor.py` (`revizor-lift@2`). It does five things:
- strips the instrumentation;
- converts Intel to AT&T (`oracle.translate.asm.intel_to_att`);
- renders the body into `pht_v1` (`render_spec_gate_tainted`) and compiles it with the template's clang;
- tries the attacker register in rax, rbx, rcx, rdx, rsi, rdi;
- calls `pointer-lift@1`.

Results: `oracle/harness/pointer/results/lift_revizor_v1_88_masks.jsonl`.

| strip policy | wrappable / 88 |
|---|---|
| masks (drop only `and r64, 0b1{13}` / `0b1{10}000` + measurement markers) | **8** |
| all (drop every `# instrumentation` line) | 5 (a subset of the 8) |

The masks policy is adopted. Dropping the fault guards makes `idiv` and similar instructions fault on the architectural path. Prereg draft item 5 has been updated to match.

The 80 not wrappable all fail with "no input register reaches a cache transmit". Over all six registers, almost every try ends with "no cache transmit": no speculative load depends on the planted value. A few end with alphabet < 4 or an architectural fault. Revizor's violations mostly come from inputs and register values that the template's single attacker-index binding does not reproduce.

Broken-input fix. With `revizor-lift@1`, all 8 wrappable lifts had `lift_broken=True`. Cause: on one in-bounds index (14, 15 or 10), the body's word load overlaps the planted slot at index 16, so the architectural run dereferences the plant. Seven of the 8 also used that index for training, which would leak with no speculation involved. `revizor-lift@2` recomputes broken inputs over the whole training set (pointer-lift caps the list at 6) and drops them. After the fix, still 8/8 are wrappable, with clean training sets of 2–15 inputs.

| group | reg | mode | K | train | dropped | needs_page0 |
|---|---|---|---|---|---|---|
| 260918-180005 | rbx | word | 64 | 4 | 10 | yes |
| 260918-180908 | rsi | word | 64 | 12 | 14 | yes |
| 260918-181055 | rsi | word | 8 | 8 | 14 | yes |
| 260918-184845 | rbx | word | 64 | 12 | 14 | yes |
| 260918-193640 | rsi | byte | 4 | 15 | 15 | yes |
| 260918-195431 | rcx | word | 29 | 12 | 14 | yes |
| 260918-200119 | rax | word | 64 | 2 | — | no |
| 260918-200603 | rbx | word | 8 | 12 | 14 | yes |

Next steps:
- run these 8 lifts plus the null-body controls on the i5 (queued after store bypass and the minimiser pilot);
- re-run the lift on minimised cores once the pilot returns them. Cores should lift better, because the minimiser removes the register setup the binding fails on (a guess, not yet tested).

8/88 is far short of the sure-gadget target (≥100 bodies from ≥30 origins). Revizor lifts alone will not reach it. Generation gated by this verifier (ticket 62) carries the target.

**2026-12-21 (agent): i5 test staged.**

`oracle/harness/pointer/stage_template.py` stages each of the 8 lifted bodies in `pht_v1` as four jobs that share the body's lift parameters:
- body;
- fenced twin;
- frozen `null_empty`;
- frozen `null_nop`.

The front end's 7 gate controls are also included. Every template file hash is checked against `template.json` before staging. The stage is on the i5 at `~/template_stage`, 39 jobs, run with `SEEDS=10`.
