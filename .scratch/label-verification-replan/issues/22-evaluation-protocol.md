# Detector evaluation protocol

Type: grilling
Status: resolved
Blocked by: 16
Label: wayfinder:grilling
Map: ../map.md

## Question

How are detectors evaluated on the verified data? Grouped split (by base program, seed and compiler; FastSpec's 99.9% shared-base leak shows why), mandatory trivial baselines (single token, length, token-count random forest, positional fence rule), per-tier and per-class reporting, label provenance on every number, and which existing detectors are re-scored.

Input (2026-11-29, from "Data lineage census"): the pairs graph-model training set contains 286 rows of the locked `v54_test`, so any result that trains on that set and reports on `v54_test` is contaminated. The protocol needs a test-set hash check before every evaluation. Also: `SPECTRE_RSB` has 1 test row, and V4's 124 test rows come from 6 groups, so per-class test numbers for those classes cannot be reported without intervals.

Input (2026-12-08, from "Corpus label gate"): no corpus row (v54/v55/pairs-derived) has a verdict from any verifier for its own mechanism. Only 396 x86 windows are adjudicable, by Spectector alone; harness, Revizor and the emulator judge none. `-v 4` flags 18% of benign windows. Treat corpus labels as assumed: no tier, no audit rows. Verdicts in `oracle/corpus_gate/results/verdicts.jsonl`, keyed by sequence sha1.

## Grilling, round 1 (owner, 2026-12-20)

Owner accepted every recommendation:
1. **Primary metric:** pair accuracy (ties count ½). Secondary: per-program AUROC, and precision/recall at a cutoff fixed before scoring.
2. **Intervals:** every number has a 95% cluster-bootstrap interval, clustered by root cause (core, violation group, minimised core, or mechanism for probe sets), 10,000 resamples, and shows the cluster count. Learned detectors run at least 5 seeds, reported as mean and SD.
3. **Mandatory baselines** in every table: longer, shorter, fewer fences, the interior-fence rule, and the opcode GBM. A detector "beats" a baseline only if the paired cluster-bootstrap difference on the same stratum has an interval excluding 0.
4. **Strata:** every number is split by provenance (verified tier B/safe, tier C, verifier-made, assumed), mechanism class, safe-side kind (fence contrast vs non-fence) and family (hardware, injected, probe). No number is pooled across provenances.
5. **Training:** grouped splits by root cause, with groups joined when they share a core, base program, violation group, host function, or compiler-and-seed. Before every evaluation, check the test-set hash and its overlap with training (exact text and canonical core).
6. **Detector panel:** fixed to ticket 53's set. A new detector joins only by a dated amendment written before it is scored.
7. **Verified set and probe sets:** evaluation only, until ticket 58's rule gives verified training data. A pre-registered grouped split comes before any training on that data.
8. **Small cells:** fewer than 5 clusters shows raw counts only.

**Owner's statement of the core goal (2026-12-20):** "at the very core we just want gadgets that we can be sure that they are speculative execution vulnerability attacks. If all the gadgets need a common template around them to run and then they leak then that's good too." Recorded in the map Notes.

## Grilling, round 2 (owner, 2026-12-20)

Owner accepted every recommendation, and added: "we need to first try and produce good results and not jump to make it a measurement paper; I would prefer if we were able to actually achieve the project goal" (recorded in the map Notes).

9. **"Sure" = template leak (tier A).** Inside the class's gadget template, the harness recovers the planted secret on the speculative test on every replay, and the architectural test does not. The fenced twin in the same template does not leak, same-boot positive controls pass, and the broken check passes. Glossary: "mechanism named" revised; "gadget template" and "template leak" added.
10. **Tier A still stands alone** (prereg §2). A Spectector safe on a template leak is logged as a Spectector miss.
11. **One gadget template per mechanism class**, frozen by hash and published.
12. **Ticket 58 rewritten as "Body-in-template rule".** Real-host transplant moved to "Not yet specified" as an optional realism study.
13. **Ticket 57: the harness on lifted cores is the primary voter**, and Spectector is the second reading. Test the lift on the pilot cores first.
14. **The fence-contrast rule (ticket 16 item 11) stays a reporting rule for detector claims.** It does not block producing sure gadgets with fenced twins.

## Grilling, round 3 (owner, 2026-12-20)

15. Ticket 16 item 4 revised: the 308 injected harness-leak sides are template leaks (sure gadgets, 15 cores); their pairs stay unverified (see the revision note in ticket 16).
16. Existing harness runs are accepted under their own amendment (planted pointer: 5 seeds). Every new template run uses 10.
17. Resolve now; how many sure gadgets are "enough" goes to "Body-in-template rule" (ticket 58, item e).

## Answer

Detector evaluation protocol, decided by the owner 2026-12-20, items 1–17 above:
- **Metric:** pair accuracy is primary.
- **Intervals:** cluster-bootstrap by root cause, with the cluster count shown. Learned detectors run ≥5 seeds.
- **Baselines:** the mandatory ones go in every table. "Beats" requires a paired difference interval that excludes 0.
- **Strata:** every number is split by provenance, class, safe-side kind and family, and never pooled across provenances.
- **Training:** grouped splits, with a test-hash and overlap check before every evaluation.
- **Panel:** the detector panel is fixed and changes only by amendment.
- **Use of the verified set:** evaluation only, until verified training data exist.
- **Small cells:** fewer than 5 clusters shows counts only.

The owner also restated the core goal: gadgets certain to be speculative-execution attacks, inside a common template if needed. So "sure" means a template leak (tier A), there is one gadget template per class, ticket 58 became "Body-in-template rule", and the harness on lifted cores is ticket 57's primary voter. The aim is the goal itself, not a fallback measurement paper.

read_by: agent (Claude) wrote it; the owner decided every item.
