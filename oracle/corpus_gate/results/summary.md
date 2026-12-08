# Corpus label gate: summary

18655 unique rows (v54_train, v54_test, v55_train, corpus-derived pairs rows, x86 benign baseline). Harness, Revizor and the emulator's broken check: unrunnable on every row (a window is not a program).

## Who can judge which rows

| label | rows | x86 | translate without loss |
|---|---|---|---|
| BENIGN | 12332 | 6808 | 257 |
| BRANCH_HISTORY_INJECTION | 522 | 352 | 88 |
| INCEPTION | 896 | 561 | 20 |
| L1TF | 831 | 831 | 0 |
| MDS | 665 | 665 | 0 |
| RETBLEED | 669 | 649 | 5 |
| SPECTRE_RSB | 538 | 364 | 0 |
| SPECTRE_V1 | 920 | 916 | 0 |
| SPECTRE_V2 | 745 | 570 | 22 |
| SPECTRE_V4 | 537 | 471 | 4 |

## spectector_upstream (rows that translate without loss)

| label | n | leak | safe | abstain | unrunnable | leak rate (95% CI) |
|---|---|---|---|---|---|---|
| BENIGN | 257 | 0 | 220 | 37 | 0 | 0/220 (0.00-0.02) |
| BRANCH_HISTORY_INJECTION | 88 | 0 | 2 | 86 | 0 | 0/2 (0.00-0.66) |
| INCEPTION | 20 | 0 | 19 | 1 | 0 | 0/19 (0.00-0.17) |
| RETBLEED | 5 | 0 | 5 | 0 | 0 | 0/5 (0.00-0.43) |
| SPECTRE_V2 | 22 | 0 | 1 | 21 | 0 | 0/1 (0.00-0.79) |
| SPECTRE_V4 | 4 | 0 | 4 | 0 | 0 | 0/4 (0.00-0.49) |

Abstain reasons: path N halted at indirect jump(s) (111); step budget reached (34)

## spectector_combined_v2 (rows that translate without loss)

| label | n | leak | safe | abstain | unrunnable | leak rate (95% CI) |
|---|---|---|---|---|---|---|
| BENIGN | 257 | 0 | 0 | 257 | 0 | - |
| BRANCH_HISTORY_INJECTION | 88 | 0 | 0 | 88 | 0 | - |
| INCEPTION | 20 | 0 | 0 | 20 | 0 | - |
| RETBLEED | 5 | 0 | 0 | 5 | 0 | - |
| SPECTRE_V2 | 22 | 0 | 0 | 22 | 0 | - |
| SPECTRE_V4 | 4 | 0 | 0 | 4 | 0 | - |

Abstain reasons: -v N on a program with no endbr: nothing is speculated (396); step budget reached (145)

## spectector_combined_v4 (rows that translate without loss)

| label | n | leak | safe | abstain | unrunnable | leak rate (95% CI) |
|---|---|---|---|---|---|---|
| BENIGN | 257 | 38 | 178 | 24 | 17 | 38/216 (0.13-0.23) |
| BRANCH_HISTORY_INJECTION | 88 | 8 | 1 | 79 | 0 | 8/9 (0.56-0.98) |
| INCEPTION | 20 | 0 | 19 | 1 | 0 | 0/19 (0.00-0.17) |
| RETBLEED | 5 | 0 | 5 | 0 | 0 | 0/5 (0.00-0.43) |
| SPECTRE_V2 | 22 | 7 | 0 | 15 | 0 | 7/7 (0.65-1.00) |
| SPECTRE_V4 | 4 | 2 | 2 | 0 | 0 | 2/4 (0.15-0.85) |

Abstain reasons: step budget reached (119)
