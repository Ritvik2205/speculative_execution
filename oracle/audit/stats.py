"""Agreement statistics for section 6 of the pre-registration: raw agreement,
Cohen's kappa and Gwet's AC1 on co-adjudicated samples (both verifiers voted
leak-type or safe), each with a bootstrap 95% interval, and Krippendorff's
alpha (nominal, missing allowed) as one secondary line."""
from __future__ import annotations

import collections
import random


def _binary(pairs):
    return [(a, b) for a, b in pairs if a in ("leak", "safe") and b in ("leak", "safe")]


def raw(pairs) -> float:
    return sum(a == b for a, b in pairs) / len(pairs) if pairs else float("nan")


def cohen_kappa(pairs) -> float:
    n = len(pairs)
    if not n:
        return float("nan")
    po = raw(pairs)
    pa = sum(a == "leak" for a, _ in pairs) / n
    pb = sum(b == "leak" for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def gwet_ac1(pairs) -> float:
    n = len(pairs)
    if not n:
        return float("nan")
    po = raw(pairs)
    pi = (sum(a == "leak" for a, _ in pairs) + sum(b == "leak" for _, b in pairs)) / (2 * n)
    pe = 2 * pi * (1 - pi)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def bootstrap(fn, pairs, n_boot=2000, seed=20261208):
    if not pairs:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    vals = sorted(v for v in (fn([rng.choice(pairs) for _ in pairs]) for _ in range(n_boot))
                  if v == v)
    if not vals:
        return (float("nan"), float("nan"))
    return (vals[int(0.025 * len(vals))], vals[min(len(vals) - 1, int(0.975 * len(vals)))])


def agreement(pairs) -> dict:
    """pairs: list of (verdict_a, verdict_b) already reduced to 'leak' / 'safe' / other."""
    co = _binary(pairs)
    return {"n": len(co), "raw": raw(co), "raw_ci": bootstrap(raw, co),
            "kappa": cohen_kappa(co), "kappa_ci": bootstrap(cohen_kappa, co),
            "ac1": gwet_ac1(co), "ac1_ci": bootstrap(gwet_ac1, co)}


def krippendorff_alpha_nominal(units: list[list[str]]) -> float:
    """units: per sample, the values given by the verifiers that voted (missing left out)."""
    o = collections.Counter()
    for vals in units:
        m = len(vals)
        if m < 2:
            continue
        for i, a in enumerate(vals):
            for j, b in enumerate(vals):
                if i != j:
                    o[(a, b)] += 1 / (m - 1)
    n_c = collections.Counter()
    for (a, _), w in o.items():
        n_c[a] += w
    n = sum(n_c.values())
    if n <= 1:
        return float("nan")
    do = sum(w for (a, b), w in o.items() if a != b)
    de = sum(n_c[a] * n_c[b] for a in n_c for b in n_c if a != b) / (n - 1)
    return float("nan") if de == 0 else 1 - do / de
