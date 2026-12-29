#!/usr/bin/env python3
"""Functions the independent search runs on (prereg 2026-12-29, second, item 5), as shuffled shards; and the run.

    python3 -m oracle.harness.func.search_mix build DIR      # DIR/in/NNN.jsonl
    python3 -m oracle.harness.func.search_mix run DIR WORKERS   # DIR/out/NNN.jsonl; finished shards are kept

Groups, never pooled: `mix` (the 10,574 functions of the v59 mix); `walk cut short` (no chain, but the census gave up
on a path) and `no world` (a chain, but the lift found no input), both from the same packages, one build each.
The census is read here only to choose the functions; the search gets the text and nothing else.
"""
from __future__ import annotations

import collections
import concurrent.futures as cf
import json
import random
import subprocess
import sys
from pathlib import Path

SEED, SHARD = 20261229, 60


def functions() -> list[dict]:
    from v58.build import load
    from v59 import build as B
    half = json.loads(B.SPLITS[0].read_text())["half"]
    mix = {json.loads(l)["id"][4:] for l in open("oracle/build/v59/detect/final_mix.jsonl")}
    out, n = [], collections.Counter()
    for folder, ok in zip(B.FUNC, (lambda p: half.get(p) == "test", lambda p: True)):
        tx = {r["id"]: r for r in load(folder / "functions.jsonl") if ok(r["package"])}
        cs = [r for r in load(folder / "census.jsonl") if ok(r["package"]) and r["status"] == "ok"]
        lift = {r["id"]: r["status"] for r in load(folder / "lift.jsonl")}
        add = lambda i, g: out.append({"id": i, "package": tx[i]["package"], "group": g, "text": tx[i]["text"]})
        for i in sorted(mix & set(tx)):
            add(i, "mix")
        for g, sel in (("walk cut short", lambda r: not r["chains"] and r["truncated"]),
                       ("no world", lambda r: lift.get(r["id"]) == "abstain")):
            seen = set()
            for r in sorted(cs, key=lambda r: r["id"]):
                f = (r["package"], r["function"])
                if sel(r) and r["id"] in tx and r["id"] not in mix and f not in seen:
                    seen.add(f)
                    add(r["id"], g)
    random.Random(SEED).shuffle(out)
    return out


def shard(args):
    src, dst = args
    tmp = dst.with_suffix(".tmp")
    r = subprocess.run([sys.executable, "-m", "oracle.harness.func.search", "--functions", str(src), "--out", str(tmp), "--workers", "1"],
                       capture_output=True, text=True)
    if r.returncode:
        return f"{src.name}: exit {r.returncode}: {r.stderr[-300:]}"
    tmp.rename(dst)
    return None


def main(argv):
    d = Path(argv[1])
    (d / "in").mkdir(parents=True, exist_ok=True)
    (d / "out").mkdir(exist_ok=True)
    if argv[0] == "build":
        rows = functions()
        print(collections.Counter(r["group"] for r in rows), len({r["package"] for r in rows if r["group"] == "mix"}), "packages in mix")
        for k in range(0, len(rows), SHARD):
            (d / f"in/{k // SHARD:03d}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows[k:k + SHARD]))
        return
    todo = [(p, d / "out" / p.name) for p in sorted((d / "in").glob("*.jsonl")) if not (d / "out" / p.name).exists()]
    print(len(todo), "shards to do", flush=True)
    with cf.ThreadPoolExecutor(int(argv[2])) as ex:
        bad = [e for e in ex.map(shard, todo) if e]
    print("failed shards:", bad or "none")


if __name__ == "__main__":
    main(sys.argv[1:])
