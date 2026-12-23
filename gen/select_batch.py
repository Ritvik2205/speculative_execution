#!/usr/bin/env python3
"""Select the next template batch from a gated-gen run: wrappable, load-transmit, one body per
canonical core, no core already in an earlier batch. Store transmits are left out (the i5's store
positive control fails, so they cannot get a verdict). Screen the output with
`python3 -m oracle.harness.pointer.replay_rounds --screen` before staging.

    python3 gen/select_batch.py oracle/build/gated_gen_v3/gated.jsonl out.jsonl --prev b1.jsonl b2.jsonl --prefix g3_
"""
import argparse
import collections
import json
from pathlib import Path


def by_chain(a):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from gen.chain import of_rows
    load = lambda p: [r for r in map(json.loads, open(p)) if r["status"] == "wrappable"  # noqa: E731
                      and r["cond"] != "reference" and r["lift"]["transmit_kind"] == "load"]
    seen = {c["chain"] for p in a.prev for c in of_rows(load(p))}
    n0, rows, out, none = len(seen - {None}), load(a.gated), [], 0
    for r, c in zip(rows, of_rows(rows)):
        none += c["chain"] is None
        if c["chain"] is None or c["chain"] in seen:
            continue
        seen.add(c["chain"])
        out.append({**r, "cond": a.prefix + r["cond"], "chain": c["chain"]})
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in out))
    print(f"{len(rows)} load rows, {none} without a chain; {n0} chains in earlier batches; selected {len(out)}, one per new chain")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gated")
    ap.add_argument("out")
    ap.add_argument("--prev", nargs="*", default=[])
    ap.add_argument("--prefix", default="")
    ap.add_argument("--by-chain", action="store_true",
                    help="distinct = leak chain (gen/chain.py) instead of canonical core: one body per chain "
                         "that no --prev file holds")
    a = ap.parse_args()
    if a.by_chain:
        return by_chain(a)
    seen = {json.loads(l)["canonical"] for p in a.prev for l in open(p)}
    n0 = len(seen)
    rows = []
    for l in open(a.gated):
        try:
            rows.append(json.loads(l))
        except json.JSONDecodeError:              # a run still writing may leave a partial last line
            pass
    c, out = collections.Counter(), []
    for r in rows:
        if r["status"] != "wrappable" or r["cond"] == "reference":
            continue
        if r["canonical"] in seen:
            c["core already used"] += 1
            continue
        seen.add(r["canonical"])
        if r["lift"]["transmit_kind"] != "load":
            c["store transmit"] += 1
            continue
        out.append({**r, "cond": a.prefix + r["cond"], "attacker_reg": r.get("attacker_reg", "r15")})
    Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in out))
    print(f"{len(rows)} rows; {n0} cores in earlier batches; selected {len(out)}; skipped {dict(c)}")


if __name__ == "__main__":
    main()
