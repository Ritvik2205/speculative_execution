#!/usr/bin/env python3
"""Split the v59 packages into a training half and a final-test half, before any hardware run (prereg 2026-12-28,
second, item 4). Whole packages, drawn by seed, balanced by the number of distinct functions that lift.

Packages are ordered by that number and taken in pairs; a coin decides which one of a pair is test. A lifted
function that also occurs in func_v1 or in the other half (same text, or same name and an opcode bag with
Jaccard >= 0.8: shared code such as gnulib) is dropped from the test half, and from both halves if it is in func_v1.

Near-copies inside a package (opcode bags with Jaccard >= 0.8, linked in chains; e.g. the 74 table lookups of
libunistring) are one group. Groups, not functions, are counted, balanced and later resampled, and at most
PER_GROUP functions of a group are used, drawn by seed. Added after the lift's counts per package were seen and before
the split was drawn.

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
PER_GROUP = 3


def base(name: str) -> str:
    return re.sub(r"\.(isra|constprop|part|cold).*", "", name)


def bag(text) -> collections.Counter:
    return collections.Counter(l.split()[0] for l in text if not l.endswith(":"))


def same(a: dict, b: dict, t: float = 0.8) -> bool:
    if a["text_sha1"] == b["text_sha1"]:
        return True
    if base(a["function"]) != base(b["function"]):
        return False
    x, y = bag(a["text"]), bag(b["text"])
    return sum((x & y).values()) >= t * sum((x | y).values())


def groups(fs: list[dict]) -> dict[str, str]:
    """{program: name of its group}: builds of one function and near-copies inside its package."""
    up = {f["id"]: f["id"] for f in fs}

    def root(i):
        while up[i] != i:
            i = up[i]
        return i
    by = collections.defaultdict(list)
    for f in sorted(fs, key=lambda f: f["id"]):
        by[f["package"]].append((f, bag(f["text"])))
    for v in by.values():
        for n, (a, x) in enumerate(v):
            for b, y in v[:n]:
                if base(a["function"]) == base(b["function"]) or sum((x & y).values()) >= 0.8 * sum((x | y).values()):
                    r, s = sorted((root(a["id"]), root(b["id"])))
                    up[s] = r
    return {i: ":".join(root(i).split(":")[:2]) for i in up}


def thin(ids: list[str], group: dict[str, str], seed: int = SEED) -> list[str]:
    """At most PER_GROUP functions of each group, with all their builds."""
    names = collections.defaultdict(set)
    key = lambda i: (i.split(":")[0], base(i.split(":")[1]))
    for i in ids:
        names[group[i]].add(key(i))
    keep = {k for g, v in names.items() for k in random.Random(f"{seed}:{g}").sample(sorted(v), min(PER_GROUP, len(v)))}
    return sorted(i for i in ids if key(i) in keep)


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
    group, names = groups(L), collections.defaultdict(set)
    for f in L:
        names[f["package"]].add(group[f["id"]])
    half = halves({p: len(v) for p, v in names.items()})
    train = [f for f in functions if half.get(f["package"]) == "train"]
    by_train = collections.defaultdict(list)
    for f in train:
        by_train[base(f["function"])].append(f)
    sha_train = {f["text_sha1"] for f in train}
    twice = {f["id"] for f in L if half[f["package"]] == "test" and
             (f["text_sha1"] in sha_train or any(same(f, o) for o in by_train[base(f["function"])]))}
    use = {h: thin([f["id"] for f in L if half[f["package"]] == h and f["id"] not in twice], group) for h in ("train", "test")}
    distinct = {h: len({tuple(i.split(":")[:1]) + (base(i.split(":")[1]),) for i in v}) for h, v in use.items()}
    n_groups = {h: len({group[i] for i in v}) for h, v in use.items()}
    packages = {h: sorted({i.split(":")[0] for i in v}) for h, v in use.items()}
    return {"seed": SEED, "half": half, "programs": use, "distinct_functions": distinct, "groups": n_groups,
            "group": {i: group[i] for v in use.values() for i in v}, "packages": packages,
            "dropped_known": sorted(known), "dropped_shared": sorted(twice),
            "large_enough": n_groups["test"] >= MIN_FUNCTIONS and len(packages["test"]) >= MIN_PACKAGES}


def test_only(functions: list[dict], lifted: dict[str, dict], old: list[dict]) -> dict:
    """The second list (item 15): every lifted function with a memory bound goes to the test half, except code that
    also occurs in `old` (func_v1 and the first list): same text, or same name and Jaccard >= 0.5."""
    L = [f for f in functions if any(w["bound_from"] == "memory" for w in lifted.get(f["id"], {}).get("worlds", ()))]
    by_old, sha_old = collections.defaultdict(list), {f["text_sha1"] for f in old}
    for f in old:
        by_old[base(f["function"])].append(f)
    known = {f["id"] for f in L if f["text_sha1"] in sha_old or any(same(f, o, 0.5) for o in by_old[base(f["function"])])}
    L = [f for f in L if f["id"] not in known]
    group = groups(L)
    use = thin([f["id"] for f in L], group)
    return {"seed": SEED, "programs": {"test": use}, "group": {i: group[i] for i in use}, "groups": len({group[i] for i in use}),
            "packages": sorted({i.split(":")[0] for i in use}), "dropped_known": sorted(known)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    for k in ("--functions", "--lift", "--old-functions", "--out"):
        ap.add_argument(k, required=True, nargs="+" if k == "--old-functions" else None)
    ap.add_argument("--test-only", action="store_true", help="the second list")
    a = ap.parse_args(argv)
    read = lambda p: [json.loads(l) for l in open(p)]
    lifted, old = {r["id"]: r for r in read(a.lift) if r["status"] == "wrappable"}, [f for p in a.old_functions for f in read(p)]
    if a.test_only:
        s = test_only(read(a.functions), lifted, old)
        Path(a.out).write_text(json.dumps(s, indent=1) + "\n")
        print(len(s["programs"]["test"]), "programs,", s["groups"], "groups,", len(s["packages"]), "packages; dropped", len(s["dropped_known"]))
        return
    s = split(read(a.functions), set(lifted), old)
    Path(a.out).write_text(json.dumps(s, indent=1) + "\n")
    print({h: (s["groups"][h], "groups", s["distinct_functions"][h], "functions", len(s["programs"][h]), "programs", len(s["packages"][h]), "packages") for h in ("train", "test")},
          "dropped:", len(s["dropped_known"]), "known,", len(s["dropped_shared"]), "shared; test half large enough:", s["large_enough"])


if __name__ == "__main__":
    main()
