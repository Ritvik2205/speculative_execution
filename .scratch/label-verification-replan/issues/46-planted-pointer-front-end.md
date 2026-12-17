# Planted-pointer front end for pointer-chasing gadgets

Type: task
Status: closed
Blocked by: 45
Label: wayfinder:task
Map: ../map.md

## Question

Can the proof-of-concept harness get a front end that recovers a planted secret from pointer-chasing and byte-indexed gadgets without changing their machine code, and does it pass the harness gate on its own? Round 2 voter for PHT (owner decision 2026-12-08, kept for later).

Why: the contract front end reads secrets only through `array2[secret * 512]`, so it wraps 0 of the injected V1 pairs ("Harness on the injected V1 pairs"). Their 111 distinct cores read a word through the attacker's pointer and dereference it (secret = pointer), or index by a byte at scale 1, 2 or 8.

Idea: plant pointer-valued secrets, each pointing at a distinct probe line (at a stride the prefetcher does not join), run the tainted victim's entry, and read which line was touched. Recovery = the planted pointer's line, at a chance level fixed before any run, as the contract front end's 5-of-32 rule is.

Must have before it votes:
1. Its own positive and negative controls of the pointer-chasing kind (fenced twins; a body with no secret-dependent dereference), added to the control registry, which has none today.
2. The harness gate, judged per front end ("Proof-of-concept harness validation"); a dated prereg amendment naming it as a round 2 PHT voter.
3. Lessons from the failed Revizor adapter, whose replay readout was similar: low fire rates (2–4 % of processes) and one original that never recovered.

Estimate: a few days of build plus one validation boot on the i5; a real chance of failing the gate.

## Progress (2026-12-13): built, controls lifted, not yet run on the i5

- **Pre-registration first:** amendment 2026-12-13 (second) names the front end, its lift, measurement, verdicts, controls and per-kind gate before anything was built; (third) public fill around `arr` and (fourth) training inputs were added after lifting only the front end's own controls, each with its reason.
- **Code** (`oracle/harness/pointer/`, this branch; the shared C core and `verdicts.py` are taken from `harness/poc` at stage and score time until the owner merges):
  - `lift.py` (Mac, Unicorn, the archleak tainted world): per program the attack input, plant mode (word or byte), transmit kind (load or store), training inputs, and an alphabet of up to 64 planted values on distinct cache lines, one per page and pages two apart where possible, clear of every other access; abstains with a reason otherwise.
  - `pointer.c` (i5): maps the same world at the same addresses (own code above 1 GB), Kocher-style mistraining, Flush+Reload over the alphabet's lines, contract-shaped JSON.
  - `stage.py`, `run_pointer.sh` (one sudo: SMT off and, only if needed, `vm.mmap_min_addr` = 0, both restored on exit), `report.py` (gate per kind, verdict per program).
- **Controls** (registry `own/PP-*`, files in `oracle/harness/pointer/controls/`): positives `pos_load_chase`, `pos_load_byte8`, `pos_store_chase`; their fenced twins; `neg_no_deref` (lift: no cache transmit, so not run); `broken_arch_read` (lift: broken). All 7 runnable controls build and run under emulated amd64 (`-DSMOKE`, no timing), none needs page 0.
- Found on the way: in-bounds training reads zeros around `arr` and dereferences them with negative displacements, which the i5 cannot map (the reason for the third amendment); unaligned training inputs read a pointer split across two words (the reason for the fourth).

2026-12-17: first i5 run (`default_261217_142331`) void. The word-mode alphabet lines sat on never-written anonymous pages, which all mapped to the kernel's shared zero page, so every probe line hit. Both word-mode positives failed and the gate failed for load and store; byte-mode controls behaved as predicted. Fixed in the driver (every world page written once) under prereg amendment 2026-12-17, commit `2307bd5de`. A user-level diagnostic on the i5 (SMT on, one seed, not a result): load chase and store chase recover 32/32 in test 2 and are at chance in test 1; the fenced load chase is at chance. The whole session is to be rerun once; a second gate failure is the result.

## Answer

Yes for loads, no for stores. Run `default_261217_152924` (the second session; the first is void under prereg amendment 2026-12-17, zero-page aliasing in the driver):

- **Gate:** load PASSED (both load positives leak on all seeds, at start and end of the boot; both fenced load negatives safe; broken control broken). Store FAILED (the store-chase positive recovered nothing in the launcher run, though a user-level SMT-on diagnostic earlier the same day recovered 32/32; unexplained, open). Store-transmit programs (459) have no vote.
- **Coverage:** lift wraps 1,065 of 6,270 injected programs (606 load, 459 store); 2,841 have no cache transmit, 962 reach unmappable memory, 511 have too small an alphabet, 495 do not assemble (generator `.Lc1_-1651(%rbp)` bug), 396 are APX-only.
- **Load verdicts (606):** 227 leak, 137 safe, 220 broken, 22 abstain; 383 word-mode programs crash in test 2 (scored abstain or broken from test 1).
- **PHT round 4** (`oracle/audit/results/pht_round4/report.md`): front end and Spectector co-adjudicate 364 programs, raw agreement 98.6% (kappa 0.971, Krippendorff's alpha 0.960 over all voters). 5 disagreements, all `barrier` leak sides that hardware calls safe: 4 rest only on a secret-dependent branch whose two targets are the same instruction (front end cannot see it; the label is doubtful), 1 a real pre-fence transmit behind a long prefix (likely speculation window, not confirmed). Categorised by the agent, not yet reviewed by a person. Verified set 394 of 7,377 (5.3%, was 36): primary rule still rejected (< 10%).

**Follow-up 2026-12-17 (diagnostic, not counted):** the store gate failure is an SMT effect. Store-chase control: SMT on 199/200 processes recover, SMT off 0/200 (ABBA order; `mmap_min_addr`, CPU and `runuser` make no difference); load chase 400/400 either way. See `oracle/harness/pointer/results/diag_store_261217_174138.md`. Store verdicts would need a new amendment (run the store kind with SMT on) and a new run; round 4 stands.
