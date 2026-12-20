# i5 order after the class top-up

Type: task
Status: resolved
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

In what order do the queued i5 jobs run once the class top-up (ticket 13) finishes (~22 Dec)? Queued: the store-bypass harness and Haunted V4-4 run (ticket 40), the Revizor minimiser on the V1 10/10 violations and the top-up's L1TF violations (ticket 54), the FastSpec harness run (ticket 15), the hard-negative harness run (ticket 52). The i5 runs one job at a time: every launcher turns SMT off and restores it on exit, and all of them share one core's cache-timing channel.

## Answer

Owner, 2026-12-20, after an independent progress review against the plan of record (subagent report, summarised in ticket 52's 2026-12-20 notes): put the work that adds verified diversity first.

1. Store-bypass harness, V4-1/2/4 (ticket 40). About 1 h, and it gives the cheapest second class.
2. Revizor minimiser (ticket 54), once its pre-registration is approved. This is the only source of verified cores that are not fence twins.
3. Hard-negative harness (ticket 52). Short; staged in `oracle/build/hx_pointer_stage/`.
4. FastSpec harness run (ticket 15). Staged in `oracle/build/fastspec_harness_stage/`.

Reason: the review found that the training data is 0% verified and the verified evaluation set is about 152 PHT fence-contrast pairs. Items 3 and 4 are measurement-paper evaluation and add no verified data, so they move behind the jobs that do. read_by: agent (Claude); order decided by the owner.
