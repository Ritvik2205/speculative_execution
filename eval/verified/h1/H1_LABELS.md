# Tier-H1 verified labels from Revizor replays

Prereg amendment 2026-12-21, item 4. Built by `eval/verified/h1_labels.py`. Programs whose archived text did not match the recorded sha256: 0 (no label).

| class (mechanism) | leak | safe (fenced variant) | groups with both | unlabelled |
|---|---|---|---|---|
| SPECTRE_V1 (PHT) | 285 | 183 | 82 | {'unpaired_safe0': 157, 'flaky': 36} |
| L1TF (L1TF) | 78 | 33 | 31 | {'unpaired_safe0': 61, 'flaky': 1} |
| MDS (stale-data assist forwarding) | 71 | 27 | 25 | {'unpaired_safe0': 62, 'flaky': 8} |
| SPECTRE_V4 (store bypass (Revizor V4 config; mechanism unconfirmed)) | 85 | 25 | 24 | {'unpaired_safe0': 67, 'flaky': 1} |
