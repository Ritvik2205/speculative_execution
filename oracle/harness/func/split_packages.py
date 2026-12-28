#!/usr/bin/env python3
"""Split the v59 packages into a training half and a final-test half, before any hardware run (prereg 2026-12-28,
second, item 4). Whole packages, drawn by seed, balanced by the number of distinct functions that lift.

Packages are ordered by that number and taken in pairs; a coin decides which one of a pair is test. A lifted
function that also occurs in func_v1 or in the other half (same text, or same name and an opcode bag with
Jaccard >= 0.8: shared code such as gnulib) is dropped from the test half, and from both halves if it is in func_v1.

    python3 -m oracle.harness.func.split_packages --functions F --lift L --old-functions F0 --out split.json
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
from pathlib import Path

SEED = 20261229
MIN_FUNCTIONS, MIN_PACKAGES = 20, 5


def base(name: str) -> str:
    return re.sub(r"\.(isra|constprop|part|cold).*", "", name)


def bag(text) -> collections.Counter:
    return collections.Counter(l.split()[0] for l in text if not l.endswith(":"))


def same(a: dict, b: dict) -> bool:
    if a["text_sha1"] == b["text_sha1"]:
        return True
    if base(a["function"]) != base(b["function"]):
        return False
    x, y = bag(a["text"]), bag(b["text"])
    return sum((x & y).values()) >= 0.8 * sum((x | y).values())


def halves(count: dict[str, int], seed: int = SEED) -> dict[str, str]:
    """{package: train or test} for packages with at least one lifted function."""
    order = sorted((p for p in count if count[p]), key=lambda p: (-count[p], p))
    rng, out = random.Random(seed), {}
    for i in range(0, len(order), 2):
        pair = order[i:i + 2]
        t = rng.randrange(2)
        for k, p in enumerate(pair):
            out[p] = "test" if k == t else "train"
    return out


def split(functions: list[dict], lifted: set[str], old: list[dict]) -> dict:
    by_old, L = collections.defaultdict(list), [f for f in functions if f["id"] in lifted]
    sha_old = {f["text_sha1"] for f in old}
    for f in old:
        by_old[base(f["function"])].append(f)
    known = {f["id"] for f in L if f["text_sha1"] in sha_old or any(same(f, o) for o in by_old[base(f["function"])])}
    L = [f for f in L if f["id"] not in known]
    names = collections.defaultdict(set)
    for f in L:
        names[f["package"]].add(base(f["function"]))
    half = halves({p: len(v) for p, v in names.items()})
    train = [f for f in functions if half.get(f["package"]) == "train"]
    by_train = collections.defaultdict(list)
    for f in train:
        by_train[base(f["function"])].append(f)
    sha_train = {f["text_sha1"] for f in train}
    twice = {f["id"] for f in L if half[f["package"]] == "test" and
             (f["text_sha1"] in sha_train or any(same(f, o) for o in by_train[base(f["function"])]))}
    use = {h: sorted(f["id"] for f in L if half[f["package"]] == h and f["id"] not in twice) for h in ("train", "test")}
    distinct = {h: len({tuple(i.split(":")[:1]) + (base(i.split(":")[1]),) for i in v}) for h, v in use.items()}
    packages = {h: sorted({i.split(":")[0] for i in v}) for h, v in use.items()}
    return {"seed": SEED, "half": half, "programs": use, "distinct_functions": distinct, "packages": packages,
            "dropped_known": sorted(known), "dropped_shared": sorted(twice),
            "large_enough": distinct["test"] >= MIN_FUNCTIONS and len(packages["test"]) >= MIN_PACKAGES}


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--lift", "--old-functions", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args(argv)
    read = lambda p: [json.loads(l) for l in open(p)]
    s = split(read(a.functions), {r["id"] for r in read(a.lift) if r["status"] == "wrappable"}, read(a.old_functions))
    Path(a.out).write_text(json.dumps(s, indent=1) + "\n")
    print({h: (s["distinct_functions"][h], "functions", len(s["packages"][h]), "packages") for h in ("train", "test")},
          "dropped:", len(s["dropped_known"]), "known,", len(s["dropped_shared"]), "shared; test half large enough:", s["large_enough"])


if __name__ == "__main__":
    main()
