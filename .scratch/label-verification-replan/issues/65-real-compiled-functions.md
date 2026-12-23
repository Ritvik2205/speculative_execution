# Real compiled functions

Type: task
Status: open (corpus, census and lift done on the Mac; prereg draft 2026-12-23 (second) waits for the owner; driver not written)
Blocked by: owner approval
Label: wayfinder:task
Map: ../map.md

## Question

Do whole functions from shipped packages, with their own bounds check, leak on the i5, and does one fence stop each?

## Notes

### 2026-12-23 (agent): 49 distinct functions have a world in the emulator; no hardware run

read_by: agent (Claude); not reviewed by a person.

- `oracle/harness/func/corpus.py`, `census.py`, `lift.py`, `check_worlds.py`; tests `tests/harness_func`.
- 24,834 functions, 417 candidates, 144 wrappable (49 distinct names, 9 packages; 19 names with a memory bound). 85 of the 144 contain a stubbed call. Outputs are in `oracle/build/func_v1/` (gitignored, third-party text).
- `func-lift@1` called in-bounds cells the secret in some worlds. A test with a correct mask caught it; `@2` sweeps X. Nothing from `@1` was staged.
- Folders named `-O0-hoff` are not all -O0, by the last `-O` flag each file records: sqlite3 is -O2 in 218 of 218 files, lz4 in 15 of 16, and lua5.4 is -Os in 12 of 136. Older records that took the level from the folder name are wrong for those files.
- 190 kernel patch pairs in `eval/pairs/data/pairs_linux.jsonl` (105 x86-64) lost their labels and cannot be assembled. `realworld/rebuild_linux_asm.py` builds the x86-64 ones again and keeps a side only if its instructions equal the stored record.

Next: owner decision on the draft; driver and controls; kernel addendum.
