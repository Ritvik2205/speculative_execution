#!/usr/bin/env python3
"""Build v59: the v58 rows plus the three additions of prereg "2026-12-28 (second)", items 2, 4 and 5.

    python3 -m v59.build            # oracle/build/v59/{train,test,extra}.jsonl, v59/manifest.json
    python3 -m v59.gate             # v59/REPORT.md

a) chain-free compiled functions with one or two useless fences, at the places and in the shares of the other sources;
b) authored programs with their cuts and the intact edit, in the split v58 gave their function;
c) real functions of the training half, as shipped and with their fence, mask and cut edits.
`compiled` is then cut down until source alone passes the new gate item; what is left out goes to `extra`.
The v58 files are read and checked by hash, never rewritten. The test half of the new functions is only used to
drop training rows near it.
"""
from __future__ import annotations

import collections
import hashlib
import itertools
import json
import random

from oracle.harness.func import corpus
from v58 import build as B
from v58 import gate as G
from v58 import text

ROOT = B.ROOT
OUT = ROOT / "oracle/build/v59"
SEED = 20261229
MAX_SOURCE = 0.75
RES = ROOT / "oracle/harness/func/results"
FUNC = ROOT / "oracle/build/func_v59", ROOT / "oracle/build/func_v59b"
SPLITS = [ROOT / "oracle/harness/func/v59" / f for f in ("split.json", "split_test2.json")]
AUTHORED_RUNS = [(RES / d, "cuts.json") for d in ("victims2_cuts_v1", "victims2_cuts2_v1")]
REAL_RUNS = [(RES / "func_v59", "functions.json"), (RES / "func_v59_late", "edits.json"), (RES / "func_v59_early", "edits.json"),
             (RES / "func_v59_cuts", "cuts.json"), (RES / "func_v59_cuts2", "cuts.json")]
CUTS = ("cut_access", "cut_transmit", "cut_chain")
SPENT = {"readline:_hs_replace_history_data"}            # the same source function as one of func_v1 (item 14)
source = lambda r: "compiled" if r["stratum"] == "real" else r["stratum"]
used = lambda r: r["stratum"] == "compiled" or bool(r.get("core")) and r["kind"] != "mask_wide"      # as v58/detect/data.py
fenced = lambda r: any("fence" in l for l in r["text"])
isl = lambda l: l.endswith(":")


# ------------------------------------------------------------------ rows with a hardware label
def apply(t: list[str], edit) -> list[str]:
    """Inserted lines ("before_insn") or one replaced instruction ("insn", "old", "new")."""
    if isinstance(edit, dict) and "insn" in edit:
        at = [i for i, l in enumerate(t) if not isl(l)][edit["insn"]]
        if t[at].split() != edit["old"].split():
            raise ValueError(f"instruction {edit['insn']} is {t[at]!r}, not {edit['old']!r}")
        return t[:at] + ["\t" + edit["new"]] + t[at + 1:]
    return B.with_lines(t, edit if isinstance(edit, list) else [edit])


def labelled(runs, texts: dict[str, list[str]]) -> list[dict]:
    """{function, variant, label, source, raw} for every labelled program of `runs` whose function is in `texts`.
    The text must assemble to the bytes that ran. Two runs that disagree give no label."""
    label, job, src = {}, {}, {}
    for d, f in runs:
        jobs = {(j["function_id"], j["variant"]): j for j in json.loads((d / "jobs.json").read_text())["jobs"] if j["role"] is None}
        for k, v in B.authored_labels(json.loads((d / f).read_text())).items():
            if k[0] in texts:
                if label.setdefault(k, v) != v:
                    v = label[k] = "CONFLICT"
                job[k] = jobs[k]
                src.setdefault(k, d.name)
    keys = [k for k in sorted(label) if label[k] != "CONFLICT"]
    tries = []
    for k in keys:
        t, e = texts[k[0]], job[k].get("edit")
        tries += [(k, x) for x in ([t] if k[1] == "body" else [apply(t, e)] if e else
                                   [B.with_line(t, n, "lfence") for n in range(sum(not isl(l) for l in t))])]
    found = {}
    for (k, t), c in zip(tries, corpus.assemble([t for _, t in tries])):
        if c and hashlib.sha256(c[0]).hexdigest() == job[k]["code_sha256"]:
            found.setdefault(k, t)
    if miss := [k for k in keys if k not in found]:
        raise SystemExit(f"rows whose text does not give the bytes that ran: {miss[:5]}")
    return [{"function_id": i, "kind": v, "label": label[i, v], "source": src[i, v], "raw": found[i, v]} for i, v in keys]


def authored_rows(old: list[dict]) -> list[dict]:
    """Cuts and intact edits of the authored core programs that v58 kept, with their split."""
    parent = {r["id"].split("/", 1)[1].rsplit("/", 1)[0]: r for r in old if r["stratum"] == "authored" and r.get("core") and r["kind"] == "body"}
    texts = {r["id"]: r["text"] for r in B.load(B.VICTIMS[1] / "functions.jsonl") if r["id"] in parent}
    keep = ("cluster", "compiler", "opt", "function", "split")
    return [{"id": f"authored/{r['function_id']}/{r['kind']}", "stratum": "authored", "tier": "hardware", "core": True,
             **{k: parent[r["function_id"]][k] for k in keep}, **{k: r[k] for k in ("kind", "label", "source", "raw")}}
            for r in labelled(AUTHORED_RUNS, texts) if r["kind"] in (*CUTS, "rewire_off")]


def real_functions(half: str) -> dict[str, dict]:
    """The leaking functions of one half, without the spent one."""
    out = {}
    for folder, sp, run in zip(FUNC, SPLITS, ("func_v59", "func_v59b")):
        ids = set(json.loads(sp.read_text())["programs"].get(half, []))
        ok = {f["function"] for f in json.loads((RES / run / "functions.json").read_text())["functions"]
              if f["result"] == "leak" and f["distinct"] not in SPENT}
        out |= {r["id"]: r for r in B.load(folder / "functions.jsonl") if r["id"] in ids & ok}
    return out


def real_rows() -> list[dict]:
    fs = real_functions("train")
    return [{"id": f"real/{r['function_id']}/{r['kind']}", "stratum": "real", "tier": "hardware", "core": True, "split": "train",
             "cluster": "pkg:" + f["package"], "package": f["package"], "compiler": "gcc", "opt": f["opt"], "function": f["function"],
             **{k: r[k] for k in ("kind", "label", "source", "raw")}}
            for r in labelled(REAL_RUNS, {i: f["text"] for i, f in fs.items()}) for f in [fs[r["function_id"]]]]


# ------------------------------------------------------------------ useless fences in compiled functions
def places(t: list[str], rng) -> dict[str, list[int]]:
    """{kind: lines of the text before which a fence goes}, around one conditional jump of the function."""
    ins = [i for i, l in enumerate(t) if not isl(l)]
    op = lambda i: t[i].split()[0]
    mem = [i for i in ins if "(" in t[i] and not op(i).startswith(("lea", "nop"))]
    j = rng.choice([i for i in ins if op(i)[0] == "j" and not op(i).startswith("jmp")])
    after, before = [i for i in mem if i > j], [i for i in mem if i < j]
    nxt = lambda i: next((k for k in ins if k > i), None)
    entry = ins[1] if op(ins[0]).startswith("endbr") else ins[0]
    label = t[j].split()[-1] + ":"
    out = {"fence_pre": nxt(j), "fence_entry": entry, "fence_load": before[-1] if before else None,
           "fence_mid": after[1] if len(after) > 1 else None, "fence_post": nxt(after[1]) if len(after) > 1 else None,
           "fence_else": nxt(t.index(label)) if label in t else None}
    out["twin"] = out["fence_mid"]
    r = {k: [v] for k, v in out.items() if v is not None}
    return r | {f"fence_entry_{k}": [entry, *r[f"fence_{k}"]] for k in ("mid", "post") if f"fence_{k}" in r}


def with_useless_fence(r: dict, shares: dict[str, int], rng) -> dict:
    """The row with one or two fences. The kind is drawn in `shares`, the shares of the other sources."""
    for _ in range(50):
        kind = rng.choices(sorted(shares), [shares[k] for k in sorted(shares)])[0]
        at = places(r["text"], rng).get(kind)
        if at:
            break
    else:
        at = places(r["text"], rng)["fence_entry"]
        kind = "fence_entry"
    t = list(r["text"])
    for i in sorted(at, reverse=True):
        t.insert(i, "\tlfence")
    return {**r, "id": f"{r['id']}/{kind}", "text": t, "kind": f"{r['kind']}+fence", "place": kind, "source": "debian+fence"}


# ------------------------------------------------------------------ source alone
def source_alone(train: list[dict], test: list[dict]) -> float:
    """Best rule "these sources are LEAK" on train, its balanced accuracy on test."""
    def table(rs):
        c = collections.Counter((source(r), r["label"]) for r in rs)
        n = {l: sum(v for (_, x), v in c.items() if x == l) for l in ("LEAK", "SAFE")}
        return lambda S: (sum(c[s, "LEAK"] for s in S) / n["LEAK"] + 1 - sum(c[s, "SAFE"] for s in S) / n["SAFE"]) / 2
    f, g = table(train), table(test)
    ss = sorted({source(r) for r in train})
    return g(max((S for k in range(len(ss) + 1) for S in itertools.combinations(ss, k)), key=f))


def most(other: list[dict], pool: list[dict]) -> int:
    """How many rows of `pool`, in order, may join `other` with source alone at most MAX_SOURCE."""
    lo, hi = 0, len(pool)
    while lo < hi:
        m = (lo + hi + 1) // 2
        x = other + pool[:m]
        lo, hi = (m, hi) if source_alone(x, x) <= MAX_SOURCE else (lo, m - 1)
    return lo


def in_turns(rs: list[dict], rng) -> list[dict]:
    """Shuffled, then one row of each package, compiler and kind in turn."""
    by = collections.defaultdict(list)
    for r in rng.sample(rs, len(rs)):
        by[r["package"], r["compiler"], r["kind"]].append(r)
    return [r for _, _, r in sorted(((i, k, r) for k, v in by.items() for i, r in enumerate(v)), key=lambda x: x[:2])]


def compiled_part(rows: list[dict], split: str) -> tuple[list[dict], list[dict]]:
    """(kept, left out) of one split: plain rows, and rows with a useless fence, each as many as item 5 allows."""
    rng = random.Random(f"{SEED}:{split}")
    other = [r for r in rows if r["split"] == split and r["stratum"] != "compiled" and used(r)]
    order = in_turns([r for r in rows if r["split"] == split and r["stratum"] == "compiled"], rng)
    plain = order[:most([r for r in other if not fenced(r)], order)]
    shares = collections.Counter(r["kind"] for r in other if fenced(r) and r["stratum"] in ("template", "authored"))
    withf = [with_useless_fence(r, shares, rng) for r in order]
    n = most([r for r in other if fenced(r)], withf)
    return plain + withf[:n], order[len(plain):] + withf[n:]


def main():
    man58 = json.loads((ROOT / "v58/manifest.json").read_text())["files"]
    old = []
    for f in ("train", "test"):
        if hashlib.sha256((B.OUT / f"{f}.jsonl").read_bytes()).hexdigest() != man58[f]["sha256"]:
            raise SystemExit(f"{f}.jsonl is not the build of v58/manifest.json")
        old += B.load(B.OUT / f"{f}.jsonl")
    new = authored_rows(old) + real_rows()
    for r, t in zip(new, text.normalise([r["raw"] for r in new])):
        r["text"] = t
        del r["raw"]
    drop, rows, labels, seen = collections.Counter(), [], collections.defaultdict(set), set()
    for r in old + new:
        labels["\n".join(r["text"] or [])].add(r["label"])
    for r in old + new:
        k = "\n".join(r["text"] or [])
        why = "does not print" if not k else "conflicting label" if len(labels[k]) > 1 else "duplicate text" if k in seen else ""
        seen.add(k)
        if why:
            drop[r["stratum"], why] += 1
        else:
            rows.append(r)
    # item 4: training rows near a leaking function of the final test, or near a spent one, leave with their program
    final = [{"text": t} for t in text.normalise([f["text"] for f in real_functions("test").values()])]
    tr = [r for r in rows if r["split"] == "train" and r["stratum"] != "revizor"]
    program = lambda r: r["id"] if r["stratum"] == "compiled" else r["id"].rsplit("/", 1)[0]
    gone = {program(r) for r in B.twins_of(tr, final + B.real_tests())}
    for r in tr:
        drop[r["stratum"], "near a real-function test row"] += program(r) in gone
    rows = [r for r in rows if r["split"] != "train" or program(r) not in gone]
    out = {s: [r for r in rows if r["split"] == s and r["stratum"] != "compiled"] for s in ("train", "test")}
    extra = []
    for s in out:
        keep, left = compiled_part(rows, s)
        out[s] += keep
        extra += [{**r, "from": s} for r in left]
    out["extra"] = extra
    OUT.mkdir(parents=True, exist_ok=True)
    man = {"seed": SEED, "v58": {k: man58[k]["sha256"] for k in ("train", "test")},
           "dropped": {" / ".join(k): v for k, v in sorted(drop.items()) if v}, "files": {}, "counts": {}}
    for name, rs in out.items():
        p = OUT / f"{name}.jsonl"
        p.write_text("".join(json.dumps(r) + "\n" for r in rs))
        man["files"][name] = {"rows": len(rs), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        man["counts"][name] = {" ".join(k): v for k, v in sorted(collections.Counter((r["stratum"], r["label"], r["kind"]) for r in rs).items())}
    (ROOT / "v59/manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
