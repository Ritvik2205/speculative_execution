# Planted-pointer lift: x sensitivity (post hoc, exploratory)

Prereg amendment 2026-12-17 (second), item 5. The committed lift (`lift.py`, `pointer-lift@1`) tried x in [16, 272, 1040]; this re-runs its transmit search with every 8-byte-aligned x from 16 to 2040 (254 values), word mode before byte mode at each x, first hit wins, over the same programs as `injected_lift.jsonl`. The full lift (training inputs, abstain rules, alphabet) is re-run only where the wide transmit differs from the narrow one; elsewhere the committed result stands (the lift is deterministic given the transmit). Mac only (Unicorn), no hardware rerun. Not a replacement for round 4's result.

Programs: 6270 (5379 assemble). Narrow search re-run on the current code reproduces the committed transmit for 5379 of 5379 assembling programs (0 differ).

## Transmit changes

| change | programs |
|---|---:|
| transmit differs (x, mode, index or kind) | 1037 |
| no transmit at [16, 272, 1040], transmit found at another x | 9 |
| transmit found at an earlier x | 1028 |
| same x, different transmit | 0 |
| transmit kind changes (among programs that had one) | 0 |
| mode changes (among programs that had one) | 0 |
| had a transmit, none under wide x | 0 |
| earlier x, same mode, kind and transmit trace index | 1028 |
| wrappable both ways, needs_page0 changes | 0 |

Newly found transmits by kind: {'store': 6, 'load': 3}; by x (top 10): {2032: 6, 2024: 1, 2008: 1, 1968: 1}.

Earlier x (committed x -> wide x, top 10): {'272->24': 333, '272->32': 198, '272->56': 169, '272->40': 157, '272->48': 52, '272->64': 40, '272->184': 39, '272->264': 34, '272->80': 5, '272->168': 1}.

## Status (wrappable vs abstain)

| committed -> wide | programs |
|---|---:|
| wrappable -> wrappable | 1065 |
| abstain -> abstain | 5205 |
| abstain -> wrappable | 0 |
| wrappable -> abstain | 0 |

Wrappable: committed 1065, wide 1065.

Programs whose status or abstain reason changes: 9.

## Abstain reasons

| status / reason | committed | wide x |
|---|---:|---:|
| abstain: no cache transmit | 2841 | 2832 |
| wrappable | 1065 | 1065 |
| abstain: architectural run of the attack input faults or reaches memory the i5 cannot map | 962 | 971 |
| abstain: does not assemble | 495 | 495 |
| abstain: assembles only as Intel APX | 396 | 396 |
| abstain: alphabet too small (2 < 4) | 257 | 257 |
| abstain: alphabet too small (0 < 4) | 170 | 170 |
| abstain: alphabet too small (1 < 4) | 82 | 82 |
| abstain: alphabet too small (3 < 4) | 2 | 2 |

## Round 4 implication

Round 4 program verdicts (run_261217_152924): {'leak': 227, 'not_run': 459, 'broken': 220, 'safe': 137, 'abstain': 22}.

Round-4 harness `safe` programs: 137 (137 in the lift set). Under wide x, 123 would get a different transmit: 123 at an earlier x, 0 at the same x; 0 change transmit kind; 0 would no longer be wrappable.

| key | committed (x, mode, kind, index) | wide (x, mode, kind, index) | wide status |
|---|---|---|---|
| 05d2716268c1 | 272, word, load, 57 | 40, word, load, 57 | wrappable, K 64, needs_page0 True |
| 080b632ea74f | 272, word, load, 46 | 40, word, load, 46 | wrappable, K 64, needs_page0 True |
| 0c59b85cf5bd | 272, word, load, 43 | 40, word, load, 43 | wrappable, K 64, needs_page0 True |
| 0f7a7c809ef8 | 272, word, load, 47 | 24, word, load, 47 | wrappable, K 64, needs_page0 True |
| 12850f946594 | 272, word, load, 29 | 24, word, load, 29 | wrappable, K 64, needs_page0 True |
| 13b28e97f4c0 | 272, word, load, 54 | 56, word, load, 54 | wrappable, K 64, needs_page0 True |
| 16f40775254e | 272, word, load, 42 | 32, word, load, 42 | wrappable, K 64, needs_page0 True |
| 18f3ed7644b0 | 272, word, load, 55 | 56, word, load, 55 | wrappable, K 64, needs_page0 True |
| 1ba3ea5e3271 | 272, word, load, 32 | 48, word, load, 32 | wrappable, K 64, needs_page0 True |
| 1cfc9974c21e | 272, word, load, 65 | 24, word, load, 65 | wrappable, K 64, needs_page0 True |
| 1d9c7848fbd0 | 272, word, load, 42 | 24, word, load, 42 | wrappable, K 64, needs_page0 True |
| 259d300e38aa | 272, word, load, 48 | 24, word, load, 48 | wrappable, K 64, needs_page0 True |
| 25ff6b6c1ddf | 272, word, load, 48 | 184, word, load, 48 | wrappable, K 64, needs_page0 True |
| 279870dea6c5 | 272, word, load, 27 | 24, word, load, 27 | wrappable, K 64, needs_page0 True |
| 27ee5e0482c6 | 272, word, load, 52 | 32, word, load, 52 | wrappable, K 64, needs_page0 True |
| 296d2818f30f | 272, word, load, 58 | 56, word, load, 58 | wrappable, K 64, needs_page0 True |
| 301d874ea58a | 272, word, load, 47 | 184, word, load, 47 | wrappable, K 64, needs_page0 False |
| 3142f9fc65b3 | 272, word, load, 29 | 184, word, load, 29 | wrappable, K 64, needs_page0 True |
| 31484d1834a8 | 272, word, load, 38 | 24, word, load, 38 | wrappable, K 64, needs_page0 True |
| 324f5a0c1761 | 272, word, load, 69 | 56, word, load, 69 | wrappable, K 64, needs_page0 False |
| 3287a406ec99 | 272, word, load, 40 | 24, word, load, 40 | wrappable, K 64, needs_page0 True |
| 33a21669fe10 | 272, word, load, 35 | 32, word, load, 35 | wrappable, K 64, needs_page0 True |
| 34bee04a882b | 272, word, load, 37 | 24, word, load, 37 | wrappable, K 64, needs_page0 True |
| 366ff3831f4c | 272, word, load, 46 | 32, word, load, 46 | wrappable, K 8, needs_page0 True |
| 36b82131304c | 272, word, load, 73 | 24, word, load, 73 | wrappable, K 64, needs_page0 True |
| 374034246920 | 272, word, load, 34 | 32, word, load, 34 | wrappable, K 8, needs_page0 True |
| 3839ce0ef44f | 272, word, load, 33 | 40, word, load, 33 | wrappable, K 64, needs_page0 False |
| 39eb07ea8d14 | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 64, needs_page0 True |
| 3ac5cddf2073 | 272, word, load, 59 | 56, word, load, 59 | wrappable, K 64, needs_page0 True |
| 3dd9e47f1ed3 | 272, word, load, 36 | 24, word, load, 36 | wrappable, K 64, needs_page0 True |
| 3e32408cc5d9 | 272, word, load, 63 | 24, word, load, 63 | wrappable, K 64, needs_page0 True |
| 41cba8a48c61 | 272, word, load, 39 | 80, word, load, 39 | wrappable, K 64, needs_page0 True |
| 47251d8966c6 | 272, word, load, 64 | 24, word, load, 64 | wrappable, K 64, needs_page0 True |
| 4a1c7c6ad20c | 272, word, load, 64 | 24, word, load, 64 | wrappable, K 64, needs_page0 True |
| 4aa08f7b982b | 272, word, load, 40 | 24, word, load, 40 | wrappable, K 64, needs_page0 True |
| 4af03bdd9720 | 272, word, load, 41 | 24, word, load, 41 | wrappable, K 64, needs_page0 False |
| 51e8a957a4de | 272, word, load, 47 | 64, word, load, 47 | wrappable, K 64, needs_page0 True |
| 521a7d9eb07e | 272, word, load, 46 | 40, word, load, 46 | wrappable, K 64, needs_page0 True |
| 52552114e172 | 272, word, load, 70 | 40, word, load, 70 | wrappable, K 64, needs_page0 True |
| 541d1fe74cc5 | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 64, needs_page0 True |
| 542011f857bb | 272, word, load, 52 | 24, word, load, 52 | wrappable, K 64, needs_page0 True |
| 545f0ab5db3c | 272, word, load, 29 | 32, word, load, 29 | wrappable, K 64, needs_page0 True |
| 5521f3a8b489 | 272, word, load, 47 | 40, word, load, 47 | wrappable, K 64, needs_page0 True |
| 5a6f35446dec | 272, word, load, 90 | 56, word, load, 90 | wrappable, K 64, needs_page0 False |
| 5a977241553a | 272, word, load, 36 | 24, word, load, 36 | wrappable, K 64, needs_page0 True |
| 5b0f4e7351b5 | 272, word, load, 49 | 40, word, load, 49 | wrappable, K 64, needs_page0 False |
| 5e9c81224a93 | 272, word, load, 45 | 184, word, load, 45 | wrappable, K 64, needs_page0 True |
| 6392b6747585 | 272, word, load, 36 | 24, word, load, 36 | wrappable, K 64, needs_page0 True |
| 63bb6925488d | 272, word, load, 33 | 24, word, load, 33 | wrappable, K 64, needs_page0 False |
| 64a3aae60e00 | 272, word, load, 41 | 32, word, load, 41 | wrappable, K 8, needs_page0 False |
| 65f933ca3a54 | 272, word, load, 44 | 184, word, load, 44 | wrappable, K 64, needs_page0 True |
| 6da95ca231d9 | 272, word, load, 27 | 184, word, load, 27 | wrappable, K 64, needs_page0 True |
| 70ae205acd5c | 272, word, load, 71 | 24, word, load, 71 | wrappable, K 64, needs_page0 True |
| 74b21c3b6882 | 272, word, load, 66 | 24, word, load, 66 | wrappable, K 64, needs_page0 True |
| 755c0da6c79f | 272, word, load, 55 | 56, word, load, 55 | wrappable, K 64, needs_page0 True |
| 7732a4123753 | 272, word, load, 35 | 32, word, load, 35 | wrappable, K 64, needs_page0 False |
| 7a73b193a15b | 272, word, load, 35 | 56, word, load, 35 | wrappable, K 64, needs_page0 True |
| 7ad88e8f3bef | 272, word, load, 39 | 56, word, load, 39 | wrappable, K 64, needs_page0 True |
| 7b09a0b4e1fb | 272, word, load, 33 | 24, word, load, 33 | wrappable, K 64, needs_page0 True |
| 7bb8b8f446b3 | 272, word, load, 29 | 64, word, load, 29 | wrappable, K 64, needs_page0 False |
| 821025f5dba5 | 272, word, load, 74 | 24, word, load, 74 | wrappable, K 64, needs_page0 True |
| 862da4f51da0 | 272, word, load, 49 | 184, word, load, 49 | wrappable, K 64, needs_page0 True |
| 8643bf2b8adf | 272, word, load, 87 | 24, word, load, 87 | wrappable, K 64, needs_page0 True |
| 881e1f284b94 | 272, word, load, 64 | 24, word, load, 64 | wrappable, K 64, needs_page0 True |
| 88d673272dcb | 272, word, load, 45 | 24, word, load, 45 | wrappable, K 64, needs_page0 True |
| 89a74b52632b | 272, word, load, 43 | 24, word, load, 43 | wrappable, K 64, needs_page0 True |
| 8a184f1f7877 | 272, word, load, 42 | 40, word, load, 42 | wrappable, K 64, needs_page0 True |
| 8e1520e1171e | 272, word, load, 50 | 80, word, load, 50 | wrappable, K 64, needs_page0 True |
| 8e7d424a89dd | 272, word, load, 42 | 56, word, load, 42 | wrappable, K 64, needs_page0 False |
| 98fe9b9422e7 | 272, word, load, 36 | 24, word, load, 36 | wrappable, K 64, needs_page0 True |
| 99419edaac8e | 272, word, load, 32 | 24, word, load, 32 | wrappable, K 64, needs_page0 False |
| 9c3e9bafa5ce | 272, word, load, 49 | 32, word, load, 49 | wrappable, K 8, needs_page0 True |
| 9c594555e410 | 272, word, load, 31 | 56, word, load, 31 | wrappable, K 64, needs_page0 False |
| 9cfc740c06ec | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 64, needs_page0 True |
| 9d3a18b687c0 | 272, word, load, 47 | 24, word, load, 47 | wrappable, K 64, needs_page0 False |
| 9d672db16afb | 272, word, load, 75 | 64, word, load, 75 | wrappable, K 64, needs_page0 True |
| 9d949ffead2e | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 64, needs_page0 True |
| 9da04fc176cc | 272, word, load, 52 | 40, word, load, 52 | wrappable, K 64, needs_page0 True |
| 9db8138ab78f | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 64, needs_page0 False |
| 9e20c7f2fc54 | 272, word, load, 75 | 56, word, load, 75 | wrappable, K 64, needs_page0 True |
| 9e5274a94451 | 272, word, load, 34 | 24, word, load, 34 | wrappable, K 64, needs_page0 True |
| a2a357c1c343 | 272, word, load, 37 | 24, word, load, 37 | wrappable, K 64, needs_page0 True |
| a3284d089d04 | 272, word, load, 48 | 24, word, load, 48 | wrappable, K 64, needs_page0 True |
| a60289fcff9b | 272, word, load, 95 | 24, word, load, 95 | wrappable, K 64, needs_page0 False |
| a7be5e86e9f7 | 272, word, load, 44 | 24, word, load, 44 | wrappable, K 64, needs_page0 True |
| ae4ae605dfa6 | 272, word, load, 44 | 64, word, load, 44 | wrappable, K 64, needs_page0 True |
| aedfbea74e44 | 272, word, load, 37 | 32, word, load, 37 | wrappable, K 8, needs_page0 True |
| af93f70eb31b | 272, word, load, 41 | 24, word, load, 41 | wrappable, K 64, needs_page0 True |
| b02b6e55fa02 | 272, word, load, 35 | 56, word, load, 35 | wrappable, K 64, needs_page0 True |
| b3ab5eefce47 | 272, word, load, 54 | 32, word, load, 54 | wrappable, K 64, needs_page0 False |
| b7e529bc9c59 | 272, word, load, 39 | 64, word, load, 39 | wrappable, K 64, needs_page0 False |
| baf5ede03607 | 272, word, load, 43 | 56, word, load, 43 | wrappable, K 64, needs_page0 True |
| bb676bab1529 | 272, word, load, 33 | 56, word, load, 33 | wrappable, K 64, needs_page0 True |
| bd77f4142060 | 272, word, load, 64 | 24, word, load, 64 | wrappable, K 64, needs_page0 True |
| be216f664eb5 | 272, word, load, 33 | 24, word, load, 33 | wrappable, K 64, needs_page0 True |
| bf3ff9b815c7 | 272, word, load, 38 | 32, word, load, 38 | wrappable, K 8, needs_page0 True |
| bf56a80d66b9 | 272, word, load, 42 | 24, word, load, 42 | wrappable, K 64, needs_page0 True |
| bfb83ecb12ed | 272, word, load, 31 | 24, word, load, 31 | wrappable, K 64, needs_page0 False |
| c4ff859e9fe7 | 272, word, load, 54 | 56, word, load, 54 | wrappable, K 64, needs_page0 True |
| c584fcdd5382 | 272, word, load, 44 | 24, word, load, 44 | wrappable, K 64, needs_page0 True |
| c5859fb3ed95 | 272, word, load, 46 | 24, word, load, 46 | wrappable, K 64, needs_page0 True |
| c7dd49a05b9a | 272, word, load, 82 | 24, word, load, 82 | wrappable, K 64, needs_page0 True |
| cff392a343f2 | 272, word, load, 35 | 24, word, load, 35 | wrappable, K 64, needs_page0 False |
| d00523569966 | 272, word, load, 41 | 24, word, load, 41 | wrappable, K 64, needs_page0 True |
| d147c90f54d4 | 272, word, load, 42 | 184, word, load, 42 | wrappable, K 64, needs_page0 False |
| d18ff5c325d3 | 272, word, load, 34 | 40, word, load, 34 | wrappable, K 64, needs_page0 True |
| d34e54f1b0ff | 272, word, load, 44 | 56, word, load, 44 | wrappable, K 64, needs_page0 True |
| d3cbe494975d | 272, word, load, 63 | 24, word, load, 63 | wrappable, K 64, needs_page0 True |
| d5eb9c105829 | 272, word, load, 39 | 40, word, load, 39 | wrappable, K 64, needs_page0 False |
| d65d9ebf1e27 | 272, word, load, 63 | 56, word, load, 63 | wrappable, K 64, needs_page0 True |
| dad83119fee0 | 272, word, load, 45 | 184, word, load, 45 | wrappable, K 64, needs_page0 True |
| ddcbbe249802 | 272, word, load, 69 | 56, word, load, 69 | wrappable, K 64, needs_page0 True |
| de04855f14d9 | 272, word, load, 31 | 56, word, load, 31 | wrappable, K 64, needs_page0 False |
| df212a77f51f | 272, word, load, 40 | 24, word, load, 40 | wrappable, K 64, needs_page0 False |
| e71eae744482 | 272, word, load, 27 | 24, word, load, 27 | wrappable, K 64, needs_page0 False |
| e87545b7df3b | 272, word, load, 40 | 56, word, load, 40 | wrappable, K 64, needs_page0 True |
| ee86480c715c | 272, word, load, 34 | 56, word, load, 34 | wrappable, K 64, needs_page0 True |
| f31801baebba | 272, word, load, 54 | 40, word, load, 54 | wrappable, K 64, needs_page0 False |
| f598a53a0813 | 272, word, load, 40 | 184, word, load, 40 | wrappable, K 64, needs_page0 True |
| f64fe8581ef5 | 272, word, load, 39 | 40, word, load, 39 | wrappable, K 64, needs_page0 True |
| f6d45209e257 | 272, word, load, 48 | 24, word, load, 48 | wrappable, K 64, needs_page0 True |
| f85e86b22cc1 | 272, word, load, 29 | 32, word, load, 29 | wrappable, K 64, needs_page0 True |
| fb7c2b2cd309 | 272, word, load, 44 | 184, word, load, 44 | wrappable, K 64, needs_page0 True |

- round-4 `leak` programs with a different wide transmit: 207 of 227
- round-4 `flaky` programs with a different wide transmit: 0 of 0
- round-4 `broken` programs with a different wide transmit: 0 of 220

## Spot check of the full lift (not computed by `lift_sensitivity.py`)

For 40 of the 123 round-4 `safe` programs whose attack x moves, the full lift was re-run with wide x and its alphabet, training inputs (`train_xs`) and broken flag compared with the committed lift: identical in 40 of 40. Wide `x`, `K` and `needs_page0` for all changed programs are in `lift_wide_x.jsonl` (`full_wide`).

## Reading

Widening x never changes wrappability, transmit kind, mode or the transmit's trace position: for every program that already had a transmit, the only change is a smaller attack input (always from 272; no committed program used 1040), and in the spot check the alphabet and training inputs are unchanged too. Nine programs that had no transmit at {16, 272, 1040} get one at x >= 1968 (6 store, 3 load), and all nine still abstain, now because the architectural run of the attack input faults or reaches unmappable memory. So the narrowing recorded in item 5 does not change which programs round 4 ran or what they transmit through; it changes the attack input of 1,028 programs, including 123 of round 4's 137 harness `safe` programs. Whether an earlier x would read differently on the i5 (for example a shorter distance past `sz`) is not tested here; no hardware rerun under item 5.
