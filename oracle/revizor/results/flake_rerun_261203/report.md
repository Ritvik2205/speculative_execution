## Arm smt_on: 336 cells with all 10 repetitions (0 incomplete, left out)

| class | label from 3 runs | cells | same at all repetitions | flaky | opposite | error |
|---|---|---|---|---|---|---|
| SPECTRE_V1 | vulnerable | 31 | 30/31 (96.8%, 95% CI 83.8–99.4) | 1/31 (3.2%, 95% CI 0.6–16.2) | 0 | 0 |
| SPECTRE_V1 | mitigated | 27 | 25/27 (92.6%, 95% CI 76.6–97.9) | 0/27 (0.0%, 95% CI 0.0–12.5) | 2 | 0 |
| SPECTRE_V1 | split | 15 | – (vulnerable 3, mitigated 0) | 12/15 (80.0%, 95% CI 54.8–93.0) | 0 | 0 |
| SPECTRE_V1 | not_run | 10 | – (vulnerable 3, mitigated 4) | 3/10 (30.0%, 95% CI 10.8–60.3) | 0 | 0 |
| SPECTRE_V1 | error | 1 | – (vulnerable 0, mitigated 0) | 1/1 (100.0%, 95% CI 20.7–100.0) | 0 | 0 |
| SPECTRE_V4 | vulnerable | 26 | 25/26 (96.2%, 95% CI 81.1–99.3) | 1/26 (3.8%, 95% CI 0.7–18.9) | 0 | 0 |
| SPECTRE_V4 | mitigated | 32 | 28/32 (87.5%, 95% CI 71.9–95.0) | 4/32 (12.5%, 95% CI 5.0–28.1) | 0 | 0 |
| SPECTRE_V4 | split | 15 | – (vulnerable 5, mitigated 2) | 8/15 (53.3%, 95% CI 30.1–75.2) | 0 | 0 |
| SPECTRE_V4 | not_run | 10 | – (vulnerable 2, mitigated 8) | 0/10 (0.0%, 95% CI 0.0–27.8) | 0 | 0 |
| MDS | vulnerable | 27 | 26/27 (96.3%, 95% CI 81.7–99.3) | 1/27 (3.7%, 95% CI 0.7–18.3) | 0 | 0 |
| MDS | mitigated | 31 | 27/31 (87.1%, 95% CI 71.1–94.9) | 1/31 (3.2%, 95% CI 0.6–16.2) | 3 | 0 |
| MDS | split | 15 | – (vulnerable 9, mitigated 0) | 6/15 (40.0%, 95% CI 19.8–64.3) | 0 | 0 |
| MDS | not_run | 10 | – (vulnerable 2, mitigated 8) | 0/10 (0.0%, 95% CI 0.0–27.8) | 0 | 0 |
| L1TF | vulnerable | 27 | 27/27 (100.0%, 95% CI 87.5–100.0) | 0/27 (0.0%, 95% CI 0.0–12.5) | 0 | 0 |
| L1TF | mitigated | 31 | 29/31 (93.5%, 95% CI 79.3–98.2) | 2/31 (6.5%, 95% CI 1.8–20.7) | 0 | 0 |
| L1TF | split | 14 | – (vulnerable 0, mitigated 0) | 14/14 (100.0%, 95% CI 78.5–100.0) | 0 | 0 |
| L1TF | not_run | 10 | – (vulnerable 2, mitigated 8) | 0/10 (0.0%, 95% CI 0.0–27.8) | 0 | 0 |
| L1TF | error | 4 | – (vulnerable 2, mitigated 2) | 0/4 (0.0%, 95% CI 0.0–49.0) | 0 | 0 |

| class | variant | cells | vulnerable | mitigated | flaky | error |
|---|---|---|---|---|---|---|
| L1TF | after_load | 6 | 0 | 6 | 0 | 0 |
| L1TF | cf_fencepass | 7 | 3 | 0 | 4 | 0 |
| L1TF | cf_nofence_ess | 11 | 3 | 4 | 4 | 0 |
| L1TF | cf_nofence_non | 3 | 2 | 1 | 0 | 0 |
| L1TF | cf_nonleak | 15 | 5 | 9 | 1 | 0 |
| L1TF | entry | 9 | 5 | 2 | 2 | 0 |
| L1TF | fence_all | 6 | 0 | 6 | 0 | 0 |
| L1TF | original | 14 | 6 | 5 | 3 | 0 |
| L1TF | tail | 9 | 7 | 0 | 2 | 0 |
| L1TF | twin | 6 | 0 | 6 | 0 | 0 |
| MDS | after_load | 4 | 0 | 4 | 0 | 0 |
| MDS | cf_fencepass | 9 | 6 | 1 | 2 | 0 |
| MDS | cf_nofence_ess | 6 | 2 | 3 | 1 | 0 |
| MDS | cf_nofence_non | 6 | 3 | 2 | 1 | 0 |
| MDS | cf_nonleak | 13 | 5 | 8 | 0 | 0 |
| MDS | entry | 9 | 5 | 4 | 0 | 0 |
| MDS | fence_all | 6 | 0 | 6 | 0 | 0 |
| MDS | original | 13 | 9 | 2 | 2 | 0 |
| MDS | tail | 13 | 10 | 1 | 2 | 0 |
| MDS | twin | 4 | 0 | 4 | 0 | 0 |
| SPECTRE_V1 | cf_fencepass | 5 | 3 | 1 | 1 | 0 |
| SPECTRE_V1 | cf_nofence_ess | 5 | 2 | 3 | 0 | 0 |
| SPECTRE_V1 | cf_nofence_non | 5 | 3 | 0 | 2 | 0 |
| SPECTRE_V1 | cf_nonleak | 13 | 7 | 5 | 1 | 0 |
| SPECTRE_V1 | cf_wrong_path | 4 | 2 | 0 | 2 | 0 |
| SPECTRE_V1 | entry | 12 | 6 | 4 | 2 | 0 |
| SPECTRE_V1 | fence_all | 5 | 0 | 5 | 0 | 0 |
| SPECTRE_V1 | original | 12 | 8 | 0 | 4 | 0 |
| SPECTRE_V1 | shifted | 6 | 0 | 6 | 0 | 0 |
| SPECTRE_V1 | tail | 6 | 4 | 0 | 2 | 0 |
| SPECTRE_V1 | twin | 5 | 0 | 5 | 0 | 0 |
| SPECTRE_V1 | v1_fallthrough | 6 | 3 | 0 | 3 | 0 |
| SPECTRE_V4 | cf_after_bypass | 3 | 0 | 3 | 0 | 0 |
| SPECTRE_V4 | cf_fencepass | 10 | 5 | 0 | 5 | 0 |
| SPECTRE_V4 | cf_nofence_ess | 8 | 4 | 2 | 2 | 0 |
| SPECTRE_V4 | cf_nofence_non | 5 | 2 | 2 | 1 | 0 |
| SPECTRE_V4 | cf_nonleak | 14 | 4 | 10 | 0 | 0 |
| SPECTRE_V4 | entry | 11 | 6 | 1 | 4 | 0 |
| SPECTRE_V4 | fence_all | 5 | 0 | 5 | 0 | 0 |
| SPECTRE_V4 | original | 10 | 7 | 3 | 0 | 0 |
| SPECTRE_V4 | shifted | 6 | 0 | 6 | 0 | 0 |
| SPECTRE_V4 | tail | 7 | 4 | 2 | 1 | 0 |
| SPECTRE_V4 | twin | 4 | 0 | 4 | 0 | 0 |

Flaky cells at 10 repetitions: 54. Seen as a split within the first k repetitions:

k=2: 20, k=3: 32, k=4: 38, k=5: 42, k=6: 44, k=7: 47, k=8: 52, k=9: 52, k=10: 54

Violations per cell (count of cells): 0/10: 141, 1/10: 1, 2/10: 0, 3/10: 1, 4/10: 8, 5/10: 5, 6/10: 12, 7/10: 5, 8/10: 10, 9/10: 12, 10/10: 141

cf_nonleak: 55 cells; vulnerable 21, mitigated 32, flaky 2.

## Arm smt_off: 96 cells with all 5 repetitions (0 incomplete, left out)

| class | label from 3 runs | cells | same at all repetitions | flaky | opposite | error |
|---|---|---|---|---|---|---|
| SPECTRE_V1 | vulnerable | 8 | 8/8 (100.0%, 95% CI 67.6–100.0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| SPECTRE_V1 | mitigated | 8 | 7/8 (87.5%, 95% CI 52.9–97.8) | 0/8 (0.0%, 95% CI 0.0–32.4) | 1 | 0 |
| SPECTRE_V1 | split | 8 | – (vulnerable 3, mitigated 1) | 4/8 (50.0%, 95% CI 21.5–78.5) | 0 | 0 |
| SPECTRE_V4 | vulnerable | 8 | 8/8 (100.0%, 95% CI 67.6–100.0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| SPECTRE_V4 | mitigated | 8 | 6/8 (75.0%, 95% CI 40.9–92.9) | 1/8 (12.5%, 95% CI 2.2–47.1) | 1 | 0 |
| SPECTRE_V4 | split | 8 | – (vulnerable 7, mitigated 1) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| MDS | vulnerable | 8 | 8/8 (100.0%, 95% CI 67.6–100.0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| MDS | mitigated | 8 | 7/8 (87.5%, 95% CI 52.9–97.8) | 0/8 (0.0%, 95% CI 0.0–32.4) | 1 | 0 |
| MDS | split | 8 | – (vulnerable 8, mitigated 0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| L1TF | vulnerable | 8 | 8/8 (100.0%, 95% CI 67.6–100.0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| L1TF | mitigated | 8 | 8/8 (100.0%, 95% CI 67.6–100.0) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |
| L1TF | split | 8 | – (vulnerable 0, mitigated 8) | 0/8 (0.0%, 95% CI 0.0–32.4) | 0 | 0 |

| class | variant | cells | vulnerable | mitigated | flaky | error |
|---|---|---|---|---|---|---|
| L1TF | after_load | 1 | 0 | 1 | 0 | 0 |
| L1TF | cf_fencepass | 1 | 0 | 1 | 0 | 0 |
| L1TF | cf_nofence_ess | 2 | 0 | 2 | 0 | 0 |
| L1TF | cf_nofence_non | 2 | 1 | 1 | 0 | 0 |
| L1TF | cf_nonleak | 5 | 2 | 3 | 0 | 0 |
| L1TF | entry | 5 | 3 | 2 | 0 | 0 |
| L1TF | fence_all | 1 | 0 | 1 | 0 | 0 |
| L1TF | original | 4 | 0 | 4 | 0 | 0 |
| L1TF | tail | 3 | 2 | 1 | 0 | 0 |
| MDS | after_load | 2 | 0 | 2 | 0 | 0 |
| MDS | cf_fencepass | 4 | 4 | 0 | 0 | 0 |
| MDS | cf_nofence_ess | 1 | 0 | 1 | 0 | 0 |
| MDS | cf_nofence_non | 2 | 1 | 1 | 0 | 0 |
| MDS | cf_nonleak | 3 | 2 | 1 | 0 | 0 |
| MDS | entry | 5 | 3 | 2 | 0 | 0 |
| MDS | original | 5 | 5 | 0 | 0 | 0 |
| MDS | tail | 2 | 2 | 0 | 0 | 0 |
| SPECTRE_V1 | cf_fencepass | 1 | 1 | 0 | 0 | 0 |
| SPECTRE_V1 | cf_nofence_ess | 3 | 1 | 2 | 0 | 0 |
| SPECTRE_V1 | cf_nofence_non | 1 | 0 | 0 | 1 | 0 |
| SPECTRE_V1 | cf_nonleak | 3 | 2 | 1 | 0 | 0 |
| SPECTRE_V1 | cf_wrong_path | 1 | 1 | 0 | 0 | 0 |
| SPECTRE_V1 | entry | 4 | 2 | 1 | 1 | 0 |
| SPECTRE_V1 | fence_all | 1 | 0 | 1 | 0 | 0 |
| SPECTRE_V1 | original | 5 | 4 | 0 | 1 | 0 |
| SPECTRE_V1 | shifted | 2 | 0 | 2 | 0 | 0 |
| SPECTRE_V1 | tail | 2 | 0 | 1 | 1 | 0 |
| SPECTRE_V1 | v1_fallthrough | 1 | 1 | 0 | 0 | 0 |
| SPECTRE_V4 | cf_fencepass | 3 | 2 | 0 | 1 | 0 |
| SPECTRE_V4 | cf_nofence_ess | 2 | 2 | 0 | 0 | 0 |
| SPECTRE_V4 | cf_nofence_non | 1 | 1 | 0 | 0 | 0 |
| SPECTRE_V4 | cf_nonleak | 3 | 2 | 1 | 0 | 0 |
| SPECTRE_V4 | entry | 5 | 5 | 0 | 0 | 0 |
| SPECTRE_V4 | fence_all | 1 | 0 | 1 | 0 | 0 |
| SPECTRE_V4 | original | 4 | 2 | 2 | 0 | 0 |
| SPECTRE_V4 | shifted | 3 | 0 | 3 | 0 | 0 |
| SPECTRE_V4 | tail | 2 | 2 | 0 | 0 | 0 |

Flaky cells at 5 repetitions: 5. Seen as a split within the first k repetitions:

k=2: 2, k=3: 2, k=4: 2, k=5: 5

Violations per cell (count of cells): 0/5: 38, 1/5: 0, 2/5: 0, 3/5: 0, 4/5: 5, 5/5: 53

cf_nonleak: 14 cells; vulnerable 8, mitigated 6, flaky 0.

## SMT on against SMT off, same cells, first 5 repetitions of each

| class | SMT on | SMT off | cells |
|---|---|---|---|
| L1TF | flaky | mitigated | 9 |
| L1TF | mitigated | mitigated | 7 |
| L1TF | vulnerable | vulnerable | 8 |
| MDS | flaky | vulnerable | 3 |
| MDS | mitigated | mitigated | 7 |
| MDS | vulnerable | vulnerable | 14 |
| SPECTRE_V1 | flaky | flaky | 3 |
| SPECTRE_V1 | flaky | mitigated | 1 |
| SPECTRE_V1 | flaky | vulnerable | 1 |
| SPECTRE_V1 | mitigated | mitigated | 7 |
| SPECTRE_V1 | vulnerable | flaky | 1 |
| SPECTRE_V1 | vulnerable | vulnerable | 11 |
| SPECTRE_V4 | flaky | flaky | 1 |
| SPECTRE_V4 | flaky | vulnerable | 3 |
| SPECTRE_V4 | mitigated | mitigated | 7 |
| SPECTRE_V4 | vulnerable | vulnerable | 13 |
