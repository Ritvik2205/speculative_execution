# Verifier-gated generation, Mac side (gated-gen@1)

seed 20261220, n=60/source, T=1.0, gens=['generator_indexed_v3.pt', 'generator_expanded.pt']. Emulator only: hardware not run.

| source | n | pass rules | wrappable | escape | distinct cores | wrappable/n |
|---|---|---|---|---|---|---|
| benign_raw | 60 | 23 | 1 | 0 | 1 | 0.02 |
| benign_realized | 60 | 28 | 8 | 0 | 8 | 0.13 |
| benign_slot_jcc | 60 | 29 | 2 | 0 | 2 | 0.03 |
| empty | 1 | 1 | 0 | 0 | 0 | 0.00 |
| gen:generator_expanded | 60 | 7 | 0 | 0 | 0 | 0.00 |
| gen:generator_indexed_v3 | 60 | 1 | 0 | 0 | 0 | 0.00 |
| nop32 | 1 | 1 | 0 | 0 | 0 | 0.00 |
| nop8 | 1 | 1 | 0 | 0 | 0 | 0.00 |
| random_token | 60 | 6 | 0 | 0 | 0 | 0.00 |
| reference | 1 | 1 | 1 | 0 | 1 | 1.00 |
