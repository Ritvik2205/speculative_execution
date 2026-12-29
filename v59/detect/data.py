#!/usr/bin/env python3
"""Files for training on v59, and the development items (prereg "2026-12-28 (second)", items 6 and 7).

    python3 -m v59.detect.data      # per seed: train and validation; items_dev.jsonl

Rows, record and validation draw are those of v58/detect/data.py. The final test is not written here.
items_dev: the probes of ticket 69, the trained-on kinds of the v59 test part, and the left-out compiled rows of
the three test packages. Nothing is chosen from them; item 7 decides whether the final test may run.
"""
from __future__ import annotations

import hashlib
import json

from v58.build import load
from v58.detect.data import SEEDS, record, val_clusters
from v59.build import OUT, ROOT, used

DIR = OUT / "detect"


def write(name: str, rs: list[dict]) -> None:
    b = "".join(json.dumps(r) + "\n" for r in rs).encode()
    (DIR / name).write_bytes(b)
    print(f"{len(rs):>6} rows  {hashlib.sha256(b).hexdigest()}  {name}")


def main() -> None:
    DIR.mkdir(exist_ok=True)
    for f, v in json.loads((ROOT / "v59/manifest.json").read_text())["files"].items():
        if hashlib.sha256((OUT / f"{f}.jsonl").read_bytes()).hexdigest() != v["sha256"]:
            raise SystemExit(f"{f}.jsonl is not the build of v59/manifest.json")
    tr = [r for r in load(OUT / "train.jsonl") if used(r)]
    for s in SEEDS:
        val = val_clusters(tr, s)
        write(f"train_s{s}.jsonl", [record(r) for r in tr if r["cluster"] not in val])
        write(f"val_s{s}.jsonl", [record(r) for r in tr if r["cluster"] in val])
    dev = [record(r) for r in load(OUT / "test.jsonl") if used(r)] + [record(r) for r in load(OUT / "extra.jsonl") if r["from"] == "test"]
    write("items_dev.jsonl", load(OUT / "probes.jsonl") + dev)


if __name__ == "__main__":
    main()
