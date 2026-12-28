#!/usr/bin/env python3
"""Files for training and scoring detectors on v58 (prereg "2026-12-28: training on v58 ...", items 3 to 5).

    python3 -m v58.detect.data             # per seed: train, validation, training pairs; items of the v58 test part
    python3 -m v58.detect.data real        # items of the real functions; only after every model is frozen

Rows: `core` without `mask_wide`, plus `compiled`. Validation: in each stratum a tenth of the clusters, at least
one, drawn by the seed. The v58 test part is never in a training or validation file.
"""
from __future__ import annotations

import collections
import hashlib
import json
import random
import sys

from v58 import gate, text
from v58.build import OUT, ROOT, load

DIR = OUT / "detect"
FUNCS = ROOT / "oracle/build/func_v1"
SEEDS = range(10)
REAL = ("real_function_pairs_early", "real_function_pairs")
_FENCE_LEAK = ("fence_post", "fence_else", "fence_load", "fence_entry", "fence_entry_post")
_FENCE_SAFE = ("twin", "fence_pre", "fence_mid", "fence_entry_mid")
# leak kind, safe kind -> group. One edit each; both sides hold the same instructions' opcodes (checked in pairs())
CONTRASTS = {**{(a, b): ("late fence" if a in ("fence_post", "fence_else", "fence_entry_post") else "early fence")
                for a in _FENCE_LEAK for b in _FENCE_SAFE},
             **{(a, b): "rewire" for a in ("body", "rewire_off") for b in ("cut_transmit", "cut_access")},
             ("mask_reg", "mask_ok"): "mask register"}


def used(r) -> bool:
    return r["stratum"] == "compiled" or bool(r.get("core")) and r["kind"] != "mask_wide"


def rows(split: str) -> list[dict]:
    return [r for r in load(OUT / f"{split}.jsonl") if used(r)]


def record(r) -> dict:
    return {"id": r["id"], "sequence": r["text"], "label": r["label"], "arch": "x86_64", "group": r["cluster"],
            "stratum": r["stratum"], "kind": r["kind"]}


def val_clusters(train: list[dict], seed: int) -> set[str]:
    by = collections.defaultdict(set)
    for r in train:
        by[r["stratum"]].add(r["cluster"])
    out = set()
    for st in sorted(by):
        c = sorted(by[st])
        out |= set(random.Random(f"v58:{seed}:{st}").sample(c, max(1, round(len(c) / 10))))
    return out


def pairs(rs: list[dict]) -> list[dict]:
    """Leaking and safe variants of one program that differ by one edit and have the same opcodes."""
    fam = collections.defaultdict(dict)
    for r in rs:
        if r["stratum"] in ("template", "authored"):
            fam[r["id"].rsplit("/", 1)[0]][r["kind"]] = r
    out = []
    for f, v in sorted(fam.items()):
        for (a, b), group in CONTRASTS.items():
            if a in v and b in v and v[a]["label"] == "LEAK" and v[b]["label"] == "SAFE" \
                    and collections.Counter(gate.ops(v[a])) == collections.Counter(gate.ops(v[b])):
                out.append({"pair_id": f"{f}__{a}__{b}", "kind": group, "base": v[a]["cluster"], "stratum": v[a]["stratum"],
                            "leak_id": v[a]["id"], "safe_id": v[b]["id"], "leak": v[a]["text"], "safe": v[b]["text"]})
    return out


def real_pairs(name: str) -> list[dict]:
    return load(FUNCS / f"{name}.jsonl")


def real_items() -> list[dict]:
    """One item per side of the real-function pairs, in the text form of the training rows."""
    sides = {f"{n}/{p[s + '_id']}": p[s] for n in REAL for p in real_pairs(n) for s in ("leak", "safe")}
    texts = text.normalise(list(sides.values()))
    if None in texts:
        raise SystemExit("a real function does not assemble")
    return [{"id": i, "sequence": t, "arch": "x86_64", "label": "SAFE"} for i, t in zip(sides, texts)]   # label is a placeholder


def write(name: str, rs: list[dict]) -> None:
    b = "".join(json.dumps(r) + "\n" for r in rs).encode()
    (DIR / name).write_bytes(b)
    print(f"{len(rs):>6} rows  {hashlib.sha256(b).hexdigest()}  {name}")


def main(argv) -> int:
    DIR.mkdir(exist_ok=True)
    if argv == ["real"]:
        if not (ROOT / "v58/detect/freeze.json").exists():
            raise SystemExit("the models are not frozen: run  python3 -m v58.detect.report freeze")
        write("items_real.jsonl", real_items())
        return 0
    man = json.loads((ROOT / "v58/manifest.json").read_text())["files"]
    for f, v in man.items():
        name = f if f.endswith(".jsonl") else f + ".jsonl"
        if hashlib.sha256((OUT / name).read_bytes()).hexdigest() != v["sha256"]:
            raise SystemExit(f"{name} is not the build of v58/manifest.json")
    tr = rows("train")
    for s in SEEDS:
        val = val_clusters(tr, s)
        fit = [r for r in tr if r["cluster"] not in val]
        write(f"train_s{s}.jsonl", [record(r) for r in fit])
        write(f"val_s{s}.jsonl", [record(r) for r in tr if r["cluster"] in val])
        write(f"pairs_s{s}.jsonl", [{"id": p[k + "_id"], "pair_id": p["pair_id"], "side": k, "sequence": p[k], "label": l,
                                     "arch": "x86_64", "group": p["base"]}
                                    for p in pairs(fit) for k, l in (("leak", "LEAK"), ("safe", "SAFE"))])
    write("items_v58.jsonl", [record(r) for r in rows("test") + load(OUT / "test_mix.jsonl")])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
