# Minimise the V1 hardware violations into cores

Type: task
Status: open
Blocked by: 13, 40
Label: wayfinder:task
Map: ../map.md

## Question

How many distinct hardware-confirmed cores do the 285 V1 programs vulnerable at 10/10 (and the L1TF and stale-data assist forwarding violations from the class top-up) reduce to under Revizor's own minimiser (ASPLOS 2022 §5.7; recorded inputs via `oracle/revizor/scripts/rvzr_minimize_recorded.py`; instruction and fence passes), and does each core have a fenced twin that replays clean 10/10? Report distinct essential cores per class and how many put the unfenced region on a conditional branch (PHT named) vs elsewhere. Pre-register thresholds before running (proposal: at least ~50 distinct V1 cores, ~20 L1TF cores). i5 time: after the class top-up (ticket 13) and the V4-4 harness run (ticket 40). Plan of record 2026-12-18, Path B step 1; steps 2–3 (second voters on cores, transplant into real compiled code) stay in fog until this answers.

**2026-12-20 (agent).** Pre-registration drafted: `docs/prereg/2026-11-30-agreement-rules.md`, "2026-12-20 (DRAFT, not approved)". V1 population is 88 violation groups behind the 285 programs at 10/10; one program per group; 5-group timed pilot first. Waiting on owner approval. Runs second in the i5 order (ticket 55).

**2026-12-21 (agent): pilot staged.**

Population: `oracle/revizor/scripts/minimiser_population.py` writes `oracle/revizor/results/minimiser/population.jsonl`, 88 groups. None of the groups' `original` programs is among the 285 leaking programs (the top-up sampled pair sides only), so by the item 1 rule every group uses its first leaking variant in name order. The pilot is a seeded draw (seed 20261221) of 5 groups:
- 260918-175232 (entry)
- 260918-175814 (entry)
- 260918-194540 (tail)
- 260925-143458 (entry)
- 260925-143643 (cf_fencepass)

Runner: `oracle/revizor/scripts/minimise_run.py`, launched by `minimise_launch.sh` (tmux, SMT on as in the top-up). It uses the recorded inputs with the instruction pass and fence pass only. The core is replayed 10 times. The twin is the core with `lfence` before every measured instruction the fence pass left unfenced, also replayed 10 times. Each minimisation is timed. The stage is on the i5 at `~/minimiser_stage`.

### 2026-12-21: pilot result (5 groups, i5, SMT on as in the top-up)

Files: `oracle/revizor/results/minimiser/pilot_261221/`. That folder holds `results.jsonl`, the work dirs with cores and twins, and `cores_lift.json`.

| group | minimise | core 10 replays | twin 10 replays | result |
|---|---|---|---|---|
| 260918-175232 | 46 min | 10/10 | 0/10 | **core** |
| 260918-175814 | 38 min | 7/10 | 0/10 | core flaky |
| 260918-194540 | 47 min | 10/10 | 0/10 | **core** |
| 260925-143458 | 45 min | 10/10 | 0/10 | **core** |
| 260925-143643 | 15 min | – | – | minimisation failed: executor trace read exited 139 during instruction removal |

Twin builder v1 placed an `lfence` between `jcc` and `jmp` (Revizor: "Terminator not at the end of BB"), so every twin replay errored. v2 skips jumps, as Revizor's own fence pass does. Only the twins were replayed again (`--redo-twins`); the cores' replays were kept.

Against the predictions (item 7):
- past pass 1: 5/5 (prediction ≥ 80%);
- twins failing: 0/3 (prediction < 10%);
- region on a conditional branch: 3/3. The rule used here was written after the fact: the unfenced region includes instructions at the target of a `jcc` in the core. A few unfenced mask or compare lines also sit before the branch.

Distinct canonical cores: 3/3.

Cost: about 45 min of minimisation plus about 17 min of replays per group. The full 88 groups would take about 3.5 days of i5 time.

Lift into `pht_v1`: 0/3. Every attacker register ends in "no cache transmit". Each core brings its own speculation source, a branch on loaded or computed data (`neg [m]; jns`, `cmp; jnle`, `btc [m]; jbe`). The template's gate mispredicts the attacker-index check, but the body's own branch still goes its architectural way, so the planted pointer never reaches the transmit. These cores are self-gated PHT gadgets, and `pht_v1` (an index bounds check around the body) cannot host them.

The full run waits for the owner (item 9).
