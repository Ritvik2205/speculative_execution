# Hand-read round 6's 50 PHT disagreements

Type: task
Status: claimed
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Round 6 left 50 hardware PHT programs where Spectector says model leak and Revizor says safe (`oracle/audit/results/pht_round6/disagreements.jsonl`, frozen uncategorised, `category: null`); 31 of them are on `shifted` pairs, and no `shifted` pair is verified today. Read each one and say which side is likely wrong, under fixed categories written before reading: (a) Spectector over-approximation (a known fault in the catalogue, or a new one), (b) Revizor miss (the input classes or sandbox cannot expose a leak the program has), (c) a real disagreement in contract (both right under their own model), (d) cannot tell. The reading is a **post hoc analysis, labelled as such**: no program's label changes and the frozen set stays frozen. The output decides whether `shifted` pairs can ever be verified with the current voters, and what a targeted second voter would need. Independent progress review 2026-12-20, step 7.
