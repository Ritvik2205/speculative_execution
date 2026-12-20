# Independent progress review, 2026-12-20

Read-only review by a subagent (Claude) given pointers to the sources, not the main session's conclusions. Model output; not reviewed by a person. It took its numbers from the result files and did not re-run any scorer.

**Destinations, at three levels:**
- The map's Destination is a research plan the supervisor can approve.
- The goal "verified attacks plus verified benign, big and diverse enough to train and evaluate a classifier" is in `2026-12-18-strategy-review.md:37`. That review says the current path does not converge on it.
- The plan of record reaches that goal only at the end of Path B (steps 2–3).

**Verified vs assumed:**
- v54/v55 training corpus: 0 verified.
- PHT round 6 frozen: 546 of 7,377 programs and samples. Under the sceptical re-score: 188 (152 pairs, 162 hardware programs, 32 Revizor groups, no harness-leak tier). Every safe side is a fence contrast, so the interior-fence rule scores 1.000 on them.
- L1TF, MDS and unknown mechanism: Revizor is the only voter (tier C ceiling).
- Store bypass: still pending the Haunted round.
- Benign: only fence twins and controls.
- FastSpec sample: no harness run yet.

**Distance to the goal (reviewer's judgement):**
- Trainable multi-class verified set: about 5–10%.
- PHT-only verified evaluation: about 50%.

**Blockers:**
- Only PHT has two voters.
- Verified safe means "has a fence".
- Hardware leaks reach model leak only, never leak.
- No route yet from verified programs to training windows.
- One CPU, and the i5 runs jobs one at a time.

**Ranked next steps:**
1. Minimiser (ticket 54) first on the i5.
2. Second voters on the cores.
3. Specify the transplant pilot and the window rule.
4. Resolve tickets 16 and 22.
5. Store-bypass harness plus the Haunted amendment.
6. L1TF kernel-module driver (ticket 42).
7. Hand-read round 6's 50 disagreements.

The reviewer judged that the hard-negative probes, the GINE scoring on them and the FastSpec audit do not move toward the goal.

Owner decision the same day: do steps 1–5 and 7 now and track them on the map. Resulting tickets: 54 (prereg drafted), 55, 56, 57, 58. Tickets 16 and 22 are to be grilled with the owner.
