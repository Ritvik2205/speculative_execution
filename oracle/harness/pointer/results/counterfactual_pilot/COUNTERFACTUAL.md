load positive control: True; load gate: True; families that count: 30 of 30

| variant | predicted | leak | safe | other | as predicted |
|---|---|---|---|---|---|
| cut_transmit | safe | 0 | 30 | 0 | 30/30 |
| cut_access | safe | 0 | 30 | 0 | 30/30 |
| rewire_off | leak | 29 | 0 | 1 | 29/30 |
| fence_pre | safe | 0 | 30 | 0 | 30/30 |
| fence_mid | safe | 0 | 30 | 0 | 30/30 |
| fence_post | leak | 30 | 0 | 0 | 30/30 |
| mask_ok | safe | 0 | 30 | 0 | 30/30 |
| mask_wide | leak | 30 | 0 | 0 | 30/30 |
| mask_reg | leak | 30 | 0 | 0 | 30/30 |

| contrast (leak / safe) | verified |
|---|---|
| parent / cut_transmit | 30 |
| parent / cut_access | 30 |
| rewire_off / cut_transmit | 29 |
| rewire_off / cut_access | 29 |
| fence_post / fence_pre | 30 |
| fence_post / fence_mid | 30 |
| mask_wide / mask_ok | 30 |
| mask_reg / mask_ok | 30 |

