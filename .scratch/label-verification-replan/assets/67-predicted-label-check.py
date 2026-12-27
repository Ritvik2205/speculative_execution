"""Would the gate pass if every staged victim and edit behaved as predicted? Nothing here is a label.

    python3 67-predicted-label-check.py <early stage> <late stage>
"""
import collections, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
import numpy as np
from v58 import build as B, gate as G, text

tmp = Path(tempfile.mkdtemp())
runs = list(B.VICTIM_RUNS[:3])
for name, src in zip(("early", "late"), sys.argv[1:3]):
    d = tmp / name; d.mkdir()
    jobs = (Path(src) / "jobs.json").read_text(); (d / "jobs.json").write_text(jobs)
    fam = collections.defaultdict(dict)
    for j in json.loads(jobs)["jobs"]:
        if j["role"] is None and j["variant"] not in ("body", "twin"):
            fam[j["function_id"]][j["variant"]] = j["predicted"]
    (d / "edits.json").write_text(json.dumps({"families": [{"function": k, "counts": True, "labels": v} for k, v in fam.items()]}))
    runs.append((d, "edits.json"))
B.VICTIM_RUNS = runs
rows = B.authored_rows()
for r, t in zip(rows, text.normalise([r["raw"] for r in rows])):
    r["text"] = t
print("do not print:", sum(not r["text"] for r in rows))
seen, u = set(), []
for r in rows:
    k = "\n".join(r["text"] or [])
    if r["text"] and k not in seen:
        seen.add(k); u.append(r)
old = {s: [r for r in B.load(B.OUT / f"{s}.jsonl") if r["stratum"] != "authored"] for s in ("train", "test")}
for name in ("the core as v58/build.py marks it",):
    q = [dict(r) for r in u]
    B.split(q)
    tr, te = ([r for r in q if r["split"] == s] for s in ("train", "test"))
    gone = {r["id"].rsplit("/", 1)[0] for r in B.twins_of(tr, te + B.real_tests())}
    n = len(tr); tr = [r for r in tr if r["id"].rsplit("/", 1)[0] not in gone]
    a, b = ([r for r in s if r["core"]] for s in (tr, te))
    print(f"\n## {name}: core {len(a)} train ({sum(r['label'] == 'LEAK' for r in a)} LEAK), {len(b)} test; near-duplicates dropped {n - len(tr)}")
    x = [G.numeric(r) for r in a]
    print("   10/50/90:", {k: np.percentile([v[k] for v in x], [10, 50, 90]).round(1).tolist() for k in ("length", "labels", "jumps")},
          {o: round(float(np.mean([o in G.ops(r) for r in a])), 2) for o in ("callq", "pushq")})
    print("   authored core", {k: round(v, 3) for k, v in G.rules(a, b).items()})
    P = lambda s, extra: [r for r in old[s] if r["stratum"] == "compiled" or r.get("core")] + extra
    print("   pooled       ", {k: round(v, 3) for k, v in G.rules(P("train", a), P("test", b)).items()})

# spread over many splits of whole functions: one split has only 7 to 12 test functions
def folds(rows, k=5, reps=3):
    acc = collections.defaultdict(list)
    cl = sorted({r["cluster"] for r in rows})
    for s in range(reps):
        o = list(np.random.default_rng(s).permutation(cl)); f = {c: i % k for i, c in enumerate(o)}
        for i in range(k):
            for n, v in G.rules([r for r in rows if f[r["cluster"]] != i], [r for r in rows if f[r["cluster"]] == i]).items():
                acc["best opcode" if "opcode" in n else n].append(v)
    return {n: f"{np.mean(v):.3f}" for n, v in acc.items()}
two = [r for r in u if r["core"] and r["id"].startswith("authored/victims2")]
print("\nsecond set, mean of 15 folds:", folds(two))
print("\nfence place (10/50/90) by kind, second set")
g = collections.defaultdict(list)
for r in two:
    n = G.numeric(r)
    if n["fence present"]: g[r["label"], r["kind"]].append(n["first fence position"])
for k, v in sorted(g.items()): print("  ", *k, len(v), np.percentile(v, [10, 50, 90]).round(2))
C = [r for r in old["train"] if r["stratum"] == "compiled"]
gen = [r for r in old["train"] if r["stratum"] != "compiled" and r.get("core")]
print("\nshare of rows with a jump kind")
for o in ("jae", "jb", "ja", "jbe", "jge", "jl", "jle", "jg", "je", "jne", "js", "jns"):
    print("  ", o, {n: round(float(np.mean([o in G.ops(r) for r in q])), 2) for n, q in (("second set", two), ("generated LEAK", [r for r in gen if r["label"] == "LEAK"]), ("compiled SAFE", C))})
