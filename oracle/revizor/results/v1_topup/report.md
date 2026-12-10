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
| mitigated | incomplete | 185 |
| vulnerable | incomplete | 159 |

## Phase c: 3 programs

| 3-run label | 10-replay verdict | programs |
|---|---|---|
| vulnerable | incomplete | 3 |

## Pairs (leak side, safe side)

| phase | leak side | safe side | pairs |
|---|---|---|---|
| a | flaky | incomplete | 25 |
| a | flaky | mitigated | 30 |
| a | vulnerable | incomplete | 152 |
| a | vulnerable | mitigated | 245 |
| b | incomplete | incomplete | 212 |
| b | incomplete | mitigated | 127 |
