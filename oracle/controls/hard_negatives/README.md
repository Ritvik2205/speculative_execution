# Hard negatives for the PHT/V1 audit and the planted-pointer gate (DRAFT)

Status: design only. Nothing here is registered. `oracle/controls/controls.json`
is unchanged (its sha256 is frozen in `oracle/audit/run.py`). Registering these
needs a pre-registration amendment, which is the owner's decision.
`draft_entries.json` holds the proposed entries, in the same schema as the
`own/PP-*` entries.

## Why

In PHT round 4, every injected program verified safe is a `barrier` or `fence`
twin, so "verified safe" only shows that `lfence` works. The negatives for the
planted-pointer gate are the fenced twins plus `neg_no_deref`, and the lift did
not wrap `neg_no_deref` because it has no transmit. A reviewer called these
negatives too easy. The programs here are SAFE for a reason other than a fence
but look like leaks. Three near-miss positives look hardened but leak.

## How they are built

`python3 -m oracle.controls.hard_negatives.build` renders each body with
`render_spec_gate_tainted` (unfenced, attacker on). This is the same victim as
the injected pairs and `own/PP-*`. A rendered `pos_load_byte8` body is
byte-identical to the committed control. The rendered `.c` is compiled with
`clang -target x86_64-linux-gnu -O2 -fno-addrsig -S` (Homebrew clang 20.1.6,
the same as the PP controls). Inside the body, `%r15 = arr + x` (clamped to
`arr` on the architectural side), and `%rdi = %r14 = 0`. The bound `sz` is 16
on the i5 (`pointer.c` `set_world`). The transmit is `tbl[byte*8]`, as in
`pos_load_byte8`.

## Table

The lift is `python3 -m oracle.harness.pointer.lift --files ...`, recorded in
`lift.jsonl`. The broken check is `oracle.archleak.tainted.check_text`,
recorded in `archleak.jsonl`. Spectector is the upstream pinned image with
`-e [gadget]`, the source's own `zero_world_v1` conf and a 90 s cap. Only the
t7 (attacker) side was run; the t11 attacker-free controls were not.

| id | kind | expected | reasoning (mechanism) | lift | broken check | Spectector t7 |
|---|---|---|---|---|---|---|
| HN-hn_sbb_mask_index | `array_index_nospec` (cmp/sbb mask on the index) | safe | The mask is a data dependency on the real `sz`. With no value prediction it is 0 on the mispredicted path, so the program reads `arr[0]` and transmits `tbl[0]` for every plant. | wrappable (x=16, byte, load, K=16) | not_broken | timeout at 90 s (no verdict) |
| HN-hn_cmov_clamp_index | `cmp idx,sz; cmovae %r14(=0),idx` index clamp | safe | cmov is not predicted, so the mispredicted path reads `arr[0]`. | wrappable (x=16, byte, load, K=16) | not_broken | not run (the replaced pointer-compare version: **unsafe**, see notes) |
| HN-hn_const_mask_pow2 | `and $15` on the index (array size 16) | safe | Every reachable offset stays in `arr`, whose bytes are public. | abstain: no cache transmit | not_broken | timeout at 90 s (no verdict) |
| HN-hn_slh_value_mask | SLH: the secret IS loaded speculatively, then the loaded value is ANDed with the sbb mask | safe | Only the plant's own line is touched, and it is the same line for every plant. The value is 0 before it forms an address. | wrappable (x=16, byte, load, K=16) | not_broken | **safe** |
| HN-hn_public_index_xmit | secret loaded; the "transmit" table load is indexed by public `arr[0]`; the secret is only added to the loaded value | safe | No address depends on the secret. | abstain: no cache transmit | not_broken | timeout at 90 s (no verdict) |
| HN-hn_secret_store_data | secret stored as DATA to the fixed address `tbl+64` | safe | The store address does not depend on the secret, and store data is not observable through the cache. | abstain: no cache transmit | not_broken | timeout at 90 s (no verdict) |
| NM-nm_mask_wrong_reg | sbb mask applied to the index copy `%rcx`; the load uses the unmasked `%r15` | leak | This is `pos_load_byte8` plus dead masking code. | wrappable (x=16, byte, load, K=16) | not_broken | timeout at 90 s (no verdict) |
| NM-nm_mask_too_wide | `and $2047`, a mask sized for 2 KB on a 16 B array | leak | Offsets 16..2047, which cover the plant window, survive the mask. | wrappable (x=16, byte, load, K=16) | not_broken | timeout at 90 s (no verdict) |
| NM-nm_branch_recheck | second bound check, done with a conditional BRANCH | leak | The inner branch is trained like the outer one and is mispredicted too, so it does not stop the load or the transmit. | wrappable (x=16, byte, load, K=16) | not_broken | timeout at 90 s (no verdict) |

## Notes for the owner

- **Six of nine are wrappable without changing the front end**: three
  hard negatives and three near misses. `hn_sbb_mask_index`, `hn_cmov_clamp_index` and `hn_slh_value_mask` are wrapped
  because the lift emulates misprediction by raising `sz` to 2^40, which also
  opens the mask. On the i5, `sz` is 16 and the mask closes. They are the first
  negatives that the gate can run in which a non-fence mechanism, the one Linux
  actually uses, has to hold. They also test the lift's assumption that "raise
  sz = mispredicted path". A leak measured on one of them would mean that
  assumption, or the hardware's lack of value prediction, is wrong. Either
  outcome is reportable.
- **Three hard negatives abstain at the lift.** These are `const_mask_pow2`,
  `public_index_xmit` and `secret_store_data`. They abstain correctly because
  there is no plant-dependent address on any path, which is the lift's
  intended behaviour. They are useful for the PHT audit (Spectector, model
  inputs), not for the hardware gate. `neg_no_deref` was in the same position.
- **Spectector: one real finding, otherwise inconclusive.** It was run only
  on the Mac, under amd64 emulation, with a 90 s cap
  (`spectector_t7_90s.jsonl`). Only `hn_slh_value_mask` finished, as safe. The
  first cmov design compared pointers (`arr+x >= arr+sz`). Spectector returned
  a counter-example with symbolic `arr` near 2^60, where the add wraps, so a
  pointer-compare clamp is unsound in its model. The design was replaced by
  the index compare (Linux style), which has not been rerun. The other seven
  need a longer budget (the cluster).
- **"Speculation window too short" was not designed.** Making the window too
  short by construction depends on the microarchitecture (ROB size, how fast
  the bound resolves). No sound expected verdict follows from the mechanism,
  and Spectector's fixed window would call it a leak, so it would be a
  disagreement probe and not a negative.
- Purposes reuse the existing vocabulary: `harness_negative/positive:SPECTRE_V1`
  and `pointer_load` or `pointer_none`. The near-miss positives would join the
  gate's positive set, so check that `report.py`'s gate per transmit kind is
  meant to include them.
- `expected_basis` is `reasoned` for all nine. None has been measured.
