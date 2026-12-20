# Which labelled data we trust

Type: grilling
Status: claimed
Blocked by: 13, 14, 35, 45
Label: wayfinder:grilling
Map: ../map.md

## Question

Which labelled data do we trust, under which agreement rule? Choose the final rule among the pre-registered ones given the audit results, define the verified dataset (per class, per tier, with flaky and broken handling), and decide what happens to disagreements (dropped, separate set, or reported).

Input (2026-11-29, from "Data lineage census"): no row of `v54_train`, `v54_test` or `v55_train` has a checked label, and the B1 headline accuracy is measured against assumed labels. The decision has to cover the corpus itself, not just the hardware and verifier pools. The verdicts from "Corpus label gate" are its main input.

Input (2026-12-08, from "Corpus label gate"): no corpus row (v54/v55/pairs-derived) has a verdict from any verifier for its own mechanism. Only 396 x86 windows are adjudicable, by Spectector alone; harness, Revizor and the emulator judge none. `-v 4` flags 18% of benign windows. Treat corpus labels as assumed: no tier, no audit rows. Verdicts in `oracle/corpus_gate/results/verdicts.jsonl`, keyed by sequence sha1.
