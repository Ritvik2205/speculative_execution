# Lift Revizor cores into the PHT template

Type: task
Status: open
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Build the automatic lift that fits a Revizor V1 program or minimised core into the PHT gadget template: map the sandbox (`r14` base, main area) and Revizor's input registers onto the template's world and attacker index; remove only Revizor's own instrumentation (documented list); find the attack input by emulation, as `oracle/harness/pointer/lift.py` does; report "not wrappable" with a reason otherwise. Develop on the Mac against existing V1 violation programs (the 88 groups of ticket 54). Test on the i5 with the minimiser pilot's cores, with the null-body controls. The old Revizor adapter failed its gate (prereg 2026-12-05, second: 0–4% of processes recovered), so report how many lifted programs recover at 10/10. This also gives `shifted` pairs a possible hardware vote (ticket 56). Blocks the harness vote in "Second voters on minimised cores".
