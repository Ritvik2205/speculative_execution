#!/usr/bin/env python3
"""Score items with a trained checkpoint: {"id", "score"} lines, score = P(LEAK).

First the checkpoint must reproduce its own validation accuracy (eval/pairs/score_gine.load_model): these runs
are trained with the validation file as --test-data, so the v58 test part is not touched before the freeze.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--train", required=True)
    ap.add_argument("--val", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from eval.pairs.score_gine import load_model
    hv, model, l2i, feats, kw, _ = load_model(a.checkpoint, None, a.train, a.val, 0.005)
    items = hv.load_jsonl(Path(a.items))
    _, prob = hv.predict(model, hv.GINEDatasetV47(items, l2i, feats, **kw))
    if len(prob) != len(items):
        raise SystemExit(f"{len(items)} items in, {len(prob)} scores out")
    Path(a.out).write_text("".join(json.dumps({"id": r["id"], "score": float(p[l2i["LEAK"]])}) + "\n" for r, p in zip(items, prob)))
    print(f"wrote {len(items)} scores -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
