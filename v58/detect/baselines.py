"""Baselines trained on the same rows as the graph model: opcode counts, and the shortcut model."""
from __future__ import annotations

from collections import Counter

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction import DictVectorizer

from eval.pairs.score import MIN_SUPPORT, opcode_features
from v58 import gate


def fence_place(seq: list[str]) -> dict[str, float]:
    """Index of the first and last fence, and the distance from a fence to the nearest conditional jump; -1 = none."""
    o = gate.ops({"text": seq})
    at = [i for i, x in enumerate(o) if "fence" in x]
    jc = [i for i, x in enumerate(o) if x[0] == "j" and not x.startswith("jmp")]
    return {"first fence index": at[0] if at else -1, "last fence index": at[-1] if at else -1,
            "fence to conditional jump": min((abs(a - j) for a in at for j in jc), default=-1)}


def counts(seq):
    return {f"op {k}": v for k, v in opcode_features(seq).items()}


def shortcut(seq):
    return {**counts(seq), **{k: float(v) for k, v in gate.numeric({"text": seq}).items()}, **fence_place(seq)}


FEATURES = {"opcode counts": counts, "shortcut model": shortcut}


def fit(name: str, train: list[dict], seed: int):
    """Returns score(list of sequences) -> P(LEAK). Settings of eval/pairs/score.train_gbm, with balanced classes."""
    f = FEATURES[name]
    X = [f(r["sequence"]) for r in train]
    seen = Counter(k for x in X for k in x if k.startswith("op "))
    keep = lambda x: {k: v for k, v in x.items() if not k.startswith("op ") or seen[k] >= MIN_SUPPORT}
    vec = DictVectorizer(sparse=False)
    A = vec.fit_transform([keep(x) for x in X])
    clf = HistGradientBoostingClassifier(random_state=seed, max_iter=200, class_weight="balanced")
    clf.fit(A, [r["label"] == "LEAK" for r in train])
    return lambda seqs: clf.predict_proba(vec.transform([keep(f(s)) for s in seqs]))[:, 1] if len(seqs) else np.array([])
