# Hand-read round 6's 50 PHT disagreements

Type: task
Status: resolved
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Round 6 left 50 hardware PHT programs where Spectector says model leak and Revizor says safe (`oracle/audit/results/pht_round6/disagreements.jsonl`, frozen uncategorised, `category: null`); 31 of them are on `shifted` pairs, and no `shifted` pair is verified today. Read each one and say which side is likely wrong, under fixed categories written before reading: (a) Spectector over-approximation (a known fault in the catalogue, or a new one), (b) Revizor miss (the input classes or sandbox cannot expose a leak the program has), (c) a real disagreement in contract (both right under their own model), (d) cannot tell. The reading is a **post hoc analysis, labelled as such**: no program's label changes and the frozen set stays frozen. The output decides whether `shifted` pairs can ever be verified with the current voters, and what a targeted second voter would need. Independent progress review 2026-12-20, step 7.

## Answer (2026-12-20, post hoc)

read_by: agent (Claude), not reviewed by a person. No label changed and the frozen set is untouched. Files: `oracle/audit/results/pht_round6/disagreements_read.{jsonl,md}`; analysis scripts in `oracle/audit/reread56/`.

- **Re-runs:** 50 of 50 reproduce Spectector's leak through the round 6 code path (same image, prologue, rewrites, 300 s; one re-run each).
- **Categories:** (a) Spectector over-approximation 37, (b) Revizor miss 6, (c) contract difference 2, (d) cannot tell 5.
- **`shifted` (31): all (a).** Spectector opens a full speculation window at a `jcc` even when an `lfence` directly precedes it. The shift does not take the leak out of Revizor's inputs: in 30 of 31 the wrong-path difference matches a sibling that violates 10/10. It does take it out of the i5's reach. So `shifted` pairs disagree by construction and **cannot be verified with today's voters**. A second voter needs a speculation window bounded by branch resolution: a fence-aware Spectector rule (its own amendment and gate), or a hardware vote such as the harness on lifted Revizor programs (ticket 58's lift).
- **Other families:**
  - branch condition fenced (3, extends the known category);
  - window ignores resolution latency (1);
  - locked transmit fed by a wrong-path load (2, low confidence);
  - Revizor input misses after the deletion counterfactual (6: the recorded inputs never vary the freed address register);
  - **new:** dead-edge speculation (2): a branch that is never taken architecturally (SF of `and $8191`), which Spectector mispredicts into and Revizor's in-place training cannot.
- **Side finding:** Spectector's printed counterexample is often only a sub-line difference (27/50), and in 11/50 it is not a real x86 same-class pair. One cause is the operand-width fault from ticket 50. Each verdict is still backed by real x86 pairs.
