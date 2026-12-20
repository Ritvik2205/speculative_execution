# Body-in-template rule

Type: grilling
Status: open
Blocked by: none
Label: wayfinder:grilling
Map: ../map.md

## Question

How does any gadget become the body of its class's gadget template, so that a template leak labels it? Specify per class: (a) the template, frozen by hash (PHT: today's two-sided gate plus the planted-pointer driver; store bypass: the V4 harness template; L1TF: the kernel-module driver, ticket 42); (b) what a body may contain and what it must not (calls, stack use, fences, memory outside the template's world); (c) how the body is bound to the template: which register or memory holds the secret, the attacker index and the transmit table, and how a minimised Revizor core or a FastSpec gadget is lifted into that binding (the lift); (d) the window rule: the training unit is the body (with or without the template), labelled by its template verdict; (e) what counts as enough sure gadgets to train and evaluate a classifier, as distinct bodies per class.

Rewritten 2026-12-20 (owner, ticket 22 round 2): this ticket was "Transplant pilot and window-label rule". Transplanting into real host code is not needed for the core goal and moved to the map's "Not yet specified" as an optional realism study.
