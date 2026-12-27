load positive control: True; load gate: True; families that count: 144 of 144

| variant | predicted | leak | safe | other | as predicted |
|---|---|---|---|---|---|
| cut_transmit | safe | 0 | 138 | 1 | 138/139 |
| cut_access | safe | 0 | 128 | 0 | 128/128 |
| rewire_off | leak | 144 | 0 | 0 | 144/144 |
| fence_pre | safe | 0 | 144 | 0 | 144/144 |
| fence_mid | safe | 0 | 144 | 0 | 144/144 |
| fence_post | leak | 144 | 0 | 0 | 144/144 |
| mask_ok | safe | 0 | 144 | 0 | 144/144 |
| mask_wide | leak | 144 | 0 | 0 | 144/144 |
| mask_reg | leak | 144 | 0 | 0 | 144/144 |
| fence_load | leak | 144 | 0 | 0 | 144/144 |
| fence_entry | leak | 144 | 0 | 0 | 144/144 |
| fence_else | leak | 144 | 0 | 0 | 144/144 |

| contrast (leak / safe) | verified |
|---|---|
| parent / cut_transmit | 138 |
| parent / cut_access | 128 |
| rewire_off / cut_transmit | 138 |
| rewire_off / cut_access | 128 |
| fence_post / fence_pre | 144 |
| fence_post / fence_mid | 144 |
| mask_wide / mask_ok | 144 |
| mask_reg / mask_ok | 144 |
| fence_load / fence_pre | 144 |
| fence_load / fence_mid | 144 |
| fence_load / twin | 144 |
| fence_entry / fence_pre | 144 |
| fence_entry / fence_mid | 144 |
| fence_entry / twin | 144 |
| fence_else / fence_pre | 144 |
| fence_else / fence_mid | 144 |
| fence_else / twin | 144 |

