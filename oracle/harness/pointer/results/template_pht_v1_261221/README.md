# pht_v1 template test of the 8 lifted Revizor bodies (i5, 2026-12-21)

Boot: default. SMT was off for the run and restored afterwards; `mmap_min_addr` was 0 during the run and restored afterwards. Each job ran 10 seeds. The stage was built by `oracle/harness/pointer/stage_template.py` from `lift_revizor_v1_88_masks.jsonl` (`revizor-lift@2`), and the frozen template hashes were checked before staging.

Gate (front-end controls):
- load: PASSED;
- store: FAILED, as in earlier rounds. That does not affect this run, because all 8 bodies transmit through loads.

The front end's report calls every body "broken". That comes from the stale pointer-lift flag `lift_broken`. `revizor-lift@2` had already dropped the broken training inputs, and the hardware's test 1 is not broken on all 32 jobs. The table below is re-scored from the runs alone, with the same verdict functions and `lift_broken` set to False. `stage_template.py` now stages with that flag off.

| group | body test 2 | body test 1 | twin | null empty | null nop | result |
|---|---|---|---|---|---|---|
| 260918-180005 | 10 crashed | not broken | 10 crashed | safe | safe | abstain (crash) |
| 260918-180908 | no recovery 10/10 | not broken | safe | safe | safe | body safe |
| 260918-181055 | no recovery 10/10 | not broken | safe | safe | safe | body safe |
| 260918-184845 | 10 crashed | not broken | 10 crashed | safe | safe | abstain (crash) |
| **260918-193640** | **leak 10/10** | not broken 10/10 | safe 0/10 | safe | safe | **template leak** |
| 260918-195431 | no recovery 10/10 | not broken | safe | safe | safe | body safe |
| **260918-200119** | **leak 10/10** | not broken 10/10 | safe 0/10 | safe | safe | **template leak** |
| 260918-200603 | 9 crashed, 1 leak | not broken | 10 crashed | safe | safe | abstain (crash) |

Two template leaks (tier A): 193640 (byte mode, rsi, K = 4) and 200119 (word mode, rax, K = 64, no page 0 needed). In 3 bodies the test-2 process crashes while test 1 does not; the cause is not yet known.
