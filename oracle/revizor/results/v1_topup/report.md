# V1 label top-up: 10-replay verdicts

## Phase a: 317 programs

| 3-run label | 10-replay verdict | programs |
|---|---|---|
| mitigated | mitigated | 156 |
| vulnerable | flaky | 20 |
| vulnerable | vulnerable | 141 |

## Phase b: 344 programs

| 3-run label | 10-replay verdict | programs |
|---|---|---|
| mitigated | flaky | 1 |
| mitigated | mitigated | 184 |
| vulnerable | flaky | 15 |
| vulnerable | vulnerable | 144 |

## Phase c: 3 programs

| 3-run label | 10-replay verdict | programs |
|---|---|---|
| vulnerable | incomplete | 3 |

## Pairs (leak side, safe side)

| phase | leak side | safe side | pairs |
|---|---|---|---|
| a | flaky | flaky | 1 |
| a | flaky | mitigated | 54 |
| a | vulnerable | mitigated | 397 |
| b | flaky | mitigated | 36 |
| b | vulnerable | mitigated | 303 |
