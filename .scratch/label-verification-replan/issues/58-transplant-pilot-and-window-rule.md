# Body-in-template rule

Type: grilling
Status: resolved
Blocked by: none
Label: wayfinder:grilling
Map: ../map.md

## Question

How does any gadget become the body of its class's gadget template, so that a template leak labels it? Specify per class: (a) the template, frozen by hash (PHT: today's two-sided gate plus the planted-pointer driver; store bypass: the V4 harness template; L1TF: the kernel-module driver, ticket 42); (b) what a body may contain and what it must not (calls, stack use, fences, memory outside the template's world); (c) how the body is bound to the template: which register or memory holds the secret, the attacker index and the transmit table, and how a minimised Revizor core or a FastSpec gadget is lifted into that binding (the lift); (d) the window rule: the training unit is the body (with or without the template), labelled by its template verdict; (e) what counts as enough sure gadgets to train and evaluate a classifier, as distinct bodies per class.

Rewritten 2026-12-20 (owner, ticket 22 round 2): this ticket was "Transplant pilot and window-label rule". Transplanting into real host code is not needed for the core goal and moved to the map's "Not yet specified" as an optional realism study.

## Grilling, round 1 (owner, 2026-12-20)

Owner accepted every recommendation.
1. **PHT template:** the planted-pointer world (two-sided gate; `arr`, `sz`, `tbl`; attacker index register) is the single PHT gadget template. Kocher-style gadgets are bound to it by renaming symbols (`array1`→`arr`, `array1_size`→`sz`, `array2`→`tbl`). The contract V1 driver stays as a cross-check, not a second template.
2. **Null-body controls in every boot:** the empty body and the NOP body must be safe, and the template's positive control must leak. A boot where any of these fails labels nothing.
3. **PHT body contents.** Allowed: straight-line code with internal conditional branches, loads and stores inside the template world, and arithmetic on the index and on loaded values. Forbidden: calls, returns, indirect jumps, syscalls, `rdtsc`, stack-pointer changes, self-modifying code, fences (except in twins), and memory outside the world.
4. **Lift:** automatic. Binding is by rule and the attack input is found by emulation. No hand edits. A gadget that cannot be fitted is reported "not wrappable" with its reason, and gets no label.
5. **Training unit:** the body only. The template identity is kept as metadata.
6. **Safe bodies come in three kinds:** (a) fenced twins, (b) mitigated variants (masking, SLH, clamps), (c) benign bodies from real compiled functions, fitted by the same lift. Each must be safe in the template and Spectector safe, and is reported by kind.

## Grilling, round 2 (owner, 2026-12-20)

Owner accepted every recommendation.
7. **Sources of leaking bodies:** minimised Revizor cores, FastSpec gadgets (symbols renamed), the 15 injected cores, hand-written variants of known gadgets, and generator output. Each counts only as a template leak. Every body carries its source. Diversity is counted by canonical core, never by raw count. Generation becomes a supply source gated by the verifier.
8. **"Enough" (targets to pre-register):**
   - PHT: ≥100 distinct canonical leaking bodies from ≥30 independent origins, each with a fenced twin.
   - PHT: ≥100 non-fence safe bodies, ≥50 of them benign code.
   - One second class: ≥30 distinct leaking bodies.
   - Held-out test split: ≥30 clusters.
9. **Distinct** = canonical core (primary), with the coarse category-and-memory sequence beside it. Bodies that share a canonical core always land in the same split.
10. **Second class:** store bypass first, then L1TF.
11. **Revizor instrumentation:** the lift removes only the instrumentation Revizor inserts (sandbox masks, `r14` base: a fixed, documented list). The body is kept only if it still template-leaks, and the removal is recorded on each body.

## Grilling, round 3 (owner, 2026-12-20)

12. **Benign bodies:** compile a fixed list of open-source C projects with gcc and clang at -O0 and -O2. The list and its hashes are fixed before any run. Functions that fit the body rules are lifted, and kept only if they are template safe and Spectector safe.
13. **Generation starts only after the template produces sure gadgets from real cores.** Only the existing `gen/` generators are used, with no new model work. Bodies are gated by template leak and the broken check, and counted by canonical core.
14. **One pre-registration for the sure-gadget set**, approved before any template run on new bodies.
15. Resolved; tickets 59–63 created.

## Answer

Body-in-template rule, decided by the owner 2026-12-20 (items 1–15):
- **Template:** one gadget template per class. For PHT it is the planted-pointer world, with Kocher symbols renamed into it.
- **Controls:** null-body controls in every boot.
- **Body rules:** strict per class.
- **Lift:** automatic, with no hand edits. It removes only Revizor's own instrumentation.
- **Training unit:** the body.
- **Safe bodies:** three kinds (fenced twins, mitigated variants, benign compiled functions).
- **Sources:** every source counts if it template-leaks, generation included once cores work.
- **Distinctness:** by canonical core.
- **Targets:**
  - PHT: ≥100 distinct leaking bodies from ≥30 origins, with fenced twins;
  - PHT: ≥100 non-fence safe bodies, ≥50 of them benign;
  - store bypass: ≥30 distinct leaking bodies;
  - held-out test split: ≥30 clusters.

read_by: agent (Claude) wrote it; the owner decided every item.

Follow-ups:
- [Sure-gadget set pre-registration](59-sure-gadget-prereg.md)
- [Lift Revizor cores into the PHT template](60-lift-revizor-cores-pht-template.md)
- [x86 benign body set](61-x86-benign-bodies.md)
- [Verifier-gated generation](62-verifier-gated-generation.md)
- [Store-bypass template and bodies](63-store-bypass-template-bodies.md)
