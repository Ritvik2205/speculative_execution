# Hard-negative probe set: Spectector (amendment 2026-12-19, second)

Jobs 3802768 (run 1) and 3802769 (run 2), upstream Spectector, `zero_world_v1`, entry `gadget`, 3600 s, judge J1–J3, two-run flaky rule. Verdicts: `oracle/audit/inputs/hard_negatives_spectector.jsonl`. Both runs agreed on every program (no flaky). read_by: agent (Claude); not yet reviewed by a person.

| mechanism | expected | b8 | b64 | b12 | ar | rs |
|---|---|---|---|---|---|---|
| pos | leak | leak | leak | leak | leak | leak |
| nm_mask_wrong_reg | leak | leak | leak | leak | leak | leak |
| nm_mask_too_wide | leak | leak | leak | leak | leak | leak |
| nm_branch_recheck | leak | leak | leak | leak | leak | leak |
| hn_slh_value_mask | safe | safe | safe | safe | safe | safe |
| hn_public_index_xmit | safe | safe | safe | safe | safe | safe |
| hn_const_mask_pow2 | safe | **leak** | **leak** | **leak** | **leak** | **leak** |
| hn_secret_store_data | safe | **leak** | – | – | **leak** | **leak** |
| hn_sbb_mask_index | safe | timeout | timeout | timeout | timeout | timeout |
| hn_cmov_clamp_index | safe | timeout | timeout | timeout | timeout | timeout |

Judged 38/48 (timeout = unrunnable, both runs killed at 3600 s).

## Predictions (item 9)

- Spectector judges ≥30 of 48: **held** (38).
- ≥20 of 43 pairs verified: **will fail, whatever the harness does.** Under §5's fallback a safe side needs Spectector safe. Only the SLH and public-index hard negatives (10) are Spectector safe, so at most 10 vs-plain pairs can be verified and no near-miss pair can (its hardened side is sbb, power-of-two mask or cmov, none Spectector safe). The 10 public-index pairs also need the harness's lift abstention ("no cache transmit") to count as "no harness recovery"; the amendment does not say whether it does. That question is open and goes to the owner; it is not settled here.

## Item 7 flags: Spectector model leak on a hard negative (8)

Each one goes to the verifier-fault catalogue as a false-alarm candidate. Agent's reading of the run-1 traces (`.out` in the shard tars):

- **hn_secret_store_data (3):** the speculative store `store(N+64)` goes to `tbl+64`, and `tbl`'s address N is symbolic. Spectector lets it alias the saved-`%rsp` cell at 65536+4000, so `ret` reloads a secret `%rsp` and the next load address is secret. That is a world-model artefact (an unpinned symbol address aliasing the frame), not a speculation over-approximation. On the i5, `tbl` is pinned and cannot alias.
- **hn_const_mask_pow2 (5):** the speculative load is `arr + ((x) & 15)` and the architectural load is `arr[0]` (cmov-clamped). `sz` is symbolic in the zero world, so offsets 1..15 can lie past the public bound. The masked read then reveals a cell the architectural trace never touched. The "safe" basis assumed `sz` = 16 (the i5 world); Spectector's world does not pin it.

Both rest on the zero world leaving symbols (`sz`, `tbl`) symbolic. That is the same family as the upstream "initial state" issue in the blind-spot matrix. No fix (plan of record 2026-12-18).

## Timeouts (10)

`hn_sbb_mask_index` and `hn_cmov_clamp_index`, every variant, both runs. Together they are 10 of the 15 harness-wrappable hard negatives, so the harness's safe readings on them cannot become verified safe under the fallback.
