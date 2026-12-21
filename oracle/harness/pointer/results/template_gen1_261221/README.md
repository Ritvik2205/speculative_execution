# pht_v1 template test of 105 gated-generation bodies (i5, 2026-12-21)

Boot default, SMT off during the run and restored, `mmap_min_addr` 0 during the run and restored, 10 seeds per job (`env.txt`). Stage: `stage_template.py` from `oracle/build/gated_gen_v2/relift_batch1.jsonl` (one body per canonical core; lift_broken off). Scored by `python3 -m oracle.harness.pointer.score_template` (report.py verdict functions, unchanged) → `bodies.jsonl`.

Same-boot positive controls: load PASSED, store FAILED (as in every earlier round). Gate: load PASSED, store FAILED. Store-transmit bodies therefore get no verdict either way.

| source | transmit | template leak | body safe | abstain (crash) | abstain (broken) |
|---|---|---|---|---|---|
| realised benign | load | 50 | 1 | 3 | 1 |
| realised benign | store | (no gate) | 31* | 3 | 1 |
| masked generator_expanded | load | 10 | 0 | 1 | 0 |
| masked generator_expanded | store | (no gate) | 2* | 0 | 0 |
| masked generator_indexed_v3 | load | 2 | 0 | 0 | 0 |

\* store positive control failed, so these 0/10s are not verified safes.

**62 template leaks (tier A)**: 62 of 66 load-transmit bodies. Every one: body test 2 recovered the full 32-byte secret in 10/10 seeds, test 1 not broken, `lfence` twin safe, both null bodies safe. The 62 twins are verified safes beside a passing positive control, giving 62 leak/safe pairs. Modes: word/K=64 55, word/K=8 4, others 3.
