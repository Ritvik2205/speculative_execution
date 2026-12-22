# pht_v1 template test, batch 2: 673 gated-gen@3 bodies (i5, 2026-12-21/22)

Launched in tmux after the first attempt's ssh dropped (that attempt ran nothing). Boot default, SMT off during the run and restored, `mmap_min_addr` 0 during the run and restored, 10 seeds per job (`env.txt`). Stage: `stage_template.py` from `oracle/build/gated_gen_v3/batch2.jsonl` (load-transmit wrappable rows of gated-gen@3 written by then, one per canonical core, none shared with batch 1). Scored by `python3 -m oracle.harness.pointer.score_template` → `bodies.jsonl`. Builds: 0 failed.

Same-boot positive controls: load PASSED (start and end), store FAILED. Gate: load PASSED.

| result | bodies |
|---|---|
| **template leak (tier A)** | **611** |
| body safe (no recovery, twin safe) | 16 |
| abstain: test-2 crash (body and twin both crash) | 45 |
| abstain: broken | 1 |

All 611 leaks: test 1 not broken, `lfence` twin safe, both null bodies safe. Full 32-byte secret recovered in 10/10 seeds for 559 and 9/10 for 52 (harness verdict leak in both cases). The 611 twins are verified safes → 611 leak/safe pairs. Modes: word/K=64 579, word/K=8 29, other 3.
