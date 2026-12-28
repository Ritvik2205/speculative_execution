# Train on v58 and test on real functions

Type: task
Status: plan drafted 2026-12-28, waits for the owner's approval; nothing trained
Label: wayfinder:task
Map: ../map.md

## Question

Does a graph model trained on v58 (ticket 67) read the speculation window in real compiled functions, or only opcodes and fence position?

## Plan

`docs/prereg/2026-11-30-agreement-rules.md`, "2026-12-28 (DRAFT, not approved): training on v58 and the test on real functions".

## Found while drafting

read_by: agent (Claude); not reviewed by a person. `assets/67-graph-input-collisions.py`, no model involved.

- The graph model gets the same input for a correct mask and a too wide one, in 199 of 199 v58 pairs. The graph holds no constants. Those rows would have entered training as equal inputs with opposite labels.
- Constants alone would not settle it: the table size that decides whether a mask is narrow enough is not in the code.
- Every fence contrast gives different inputs.
- `mask_wide` is therefore left out of training in the plan. The gate still passes without it.
