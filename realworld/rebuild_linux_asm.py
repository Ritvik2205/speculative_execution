#!/usr/bin/env python3
"""Rebuild the x86_64 kernel functions of eval/pairs/data/pairs_linux.jsonl WITH their labels.

The pair records dropped every local label, so their text does not assemble. This builds the same
commits again with realworld.patch_pairs.build_asm and keeps the function as gcc wrote it. A side whose
instructions no longer equal the stored record is reported, not written.

    python3 -m realworld.rebuild_linux_asm --clone ~/specexec_realworld/linux --out eval/data/linux_functions.jsonl
"""
import argparse
import json
from pathlib import Path

from realworld import patch_pairs as PP
from realworld.asm import extract_named_functions, find_function
from realworld.records import normalise


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", type=Path, required=True)
    ap.add_argument("--records", default="eval/data/realworld_patch_linux.jsonl")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    cfg = PP.load_config("linux")
    done = set()
    if a.out.exists():
        done = {(r["commit"], r["function"], r["side"]) for r in map(json.loads, open(a.out))}
    n = bad = 0
    with open(a.out, "a") as f:
        for r in map(json.loads, open(a.records)):
            if (r["commit"], r["function"], r["side"]) in done:
                continue
            tag = f"{r['commit'][:12]} {r['function']} {r['side']}"
            try:
                asm = PP.build_asm(a.clone.expanduser(), r["provenance"]["commit_or_version"], r["file"], cfg)
                body = find_function(extract_named_functions(asm), r["function"])
                lines = PP.strip_comments(body, "x86_64")
            except Exception as e:
                bad += 1
                print(f"FAILED {tag}: {str(e)[-200:]!r}", flush=True)
                continue
            if normalise(lines) != r["sequence"]:
                bad += 1
                print(f"DIFFERS {tag}: not the stored instructions", flush=True)
                continue
            n += 1
            f.write(json.dumps({"id": f"linux:{r['commit'][:12]}:{r['function']}:{r['side']}", "package": "linux",
                                "commit": r["commit"], "file": r["file"], "function": r["function"],
                                "side": r["side"], "compiler": "gcc", "opt": "-O2", "text": lines}) + "\n")
            f.flush()
            print(f"ok {tag}", flush=True)
    print(f"written {n}, failed or different {bad}")


if __name__ == "__main__":
    main()
