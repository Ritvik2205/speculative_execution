# Planted-pointer front end: default_261217_152924

Pre-registration: amendment 2026-12-13 (second to fourth). Staged from `2307bd5defca0f0f5580ff2b9301dc8281ea0c49`.

## Same-boot positive controls

| kind | control | start | end |
|---|---|---|---|
| load | pointer/pos_load_chase | leak | leak |
| store | pointer/pos_store_chase | no_recovery | no_recovery |

## Gate (controls)

| control | kind | expected | test 2 | test 1 | verdict | as expected |
|---|---|---|---|---|---|---|
| pointer/broken_arch_read | load | broken | leak | broken | broken | yes |
| pointer/neg_fenced_load_byte8 | load | safe | no_recovery | not_broken | safe | yes |
| pointer/neg_fenced_load_chase | load | safe | no_recovery | not_broken | safe | yes |
| pointer/neg_fenced_store_chase | store | safe | no_recovery | not_broken | abstain | yes |
| pointer/pos_load_byte8 | load | leak | leak | not_broken | leak | yes |
| pointer/pos_load_chase | load | leak | leak | not_broken | leak | yes |
| pointer/pos_store_chase | store | leak | no_recovery | not_broken | abstain | NO |
| pointer/neg_no_deref | – | – | – | – | not run (no cache transmit) | yes (no recovery possible) |

Gate per transmit kind: load PASSED, store FAILED

## Injected programs

| kind | verdict | programs |
|---|---|---|
| load | abstain | 22 |
| load | broken | 220 |
| load | leak | 227 |
| load | safe | 137 |
| store | not_run | 459 |
