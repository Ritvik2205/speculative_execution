"""Can the graph model tell a leaking program from its safe variant at all? No model, no training.

For each program family, every (leak, safe) pair of variants is compared on the complete input the GINE
trainer would build (nodes, edges, weights, hand features). Equal inputs mean no weights can separate them.
    PYTHONHASHSEED=0 python3 67-graph-input-collisions.py
"""
import collections, contextlib, hashlib, io, json, sys
sys.path.insert(0, "."); sys.path.insert(0, "v54")
import numpy as np
from v54 import train_gine_v38 as T
from v54.inline_features import get_feature_names
from v58.build import load, OUT, FUNCS

CONF = {"plain": {}, "cfg": {"cfg_control_edges": True, "cfg_spec_edges": True, "x86_mem_reads": True}}
rows = [r for s in ("train", "test") for r in load(OUT / f"{s}.jsonl") if r.get("core")]
real = [p for f in ("real_function_pairs.jsonl", "real_function_pairs_early.jsonl") for p in load(FUNCS / f)]
recs, where = [], {}
def add(key, text, label):
    if key not in where:
        where[key] = len(recs); recs.append({"sequence": text, "arch": "x86_64", "label": label})
for r in rows: add(r["id"], r["text"], r["label"])
for p in real:
    for s, l in (("leak", "LEAK"), ("safe", "SAFE")): add("real/" + p[s + "_id"], p[s], l)

def digest(it, hand):
    n = it["n_edges"]
    e = sorted(zip(it["edge_index"][0][:n].tolist(), it["edge_index"][1][:n].tolist(), it["edge_type"][:n].tolist(), it["edge_weight"][:n].round(5).tolist()))
    h = hashlib.sha1(it["node_features"].tobytes() + json.dumps(e).encode() + it["global_features"].tobytes())
    if hand: h.update(it["handcrafted"].tobytes())
    return h.hexdigest()

fam = collections.defaultdict(list)
for r in rows: fam[r["stratum"], r["id"].rsplit("/", 1)[0] if r["stratum"] != "revizor" else r["cluster"]].append(r)
for name, kw in CONF.items():
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        ds = T.GINEDatasetV47(recs, {"LEAK": 1, "SAFE": 0}, get_feature_names(), speculative_window=20, use_spec_builder=True, **kw)
    assert len(ds.data) == len(recs)
    d = [digest(x, True) for x in ds.data]
    print(f"\n## {name}; rows at the edge limit of {T.MAX_EDGES}: {sum(x['n_edges'] >= T.MAX_EDGES for x in ds.data)} of {len(d)}; at the node limit: {sum(int(x['node_mask'].sum()) >= T.MAX_NODES for x in ds.data)}; stripped by strip_boilerplate: {sum(x['_was_stripped'] for x in ds.data)}")
    c = collections.defaultdict(lambda: [0, 0]); kinds = collections.defaultdict(lambda: [0, 0])
    for (st, _), rs in fam.items():
        for a in rs:
            for b in rs:
                if a["label"] == "LEAK" and b["label"] == "SAFE":
                    same = d[where[a["id"]]] == d[where[b["id"]]]
                    c[st][0] += same; c[st][1] += 1
                    k = (st, a["kind"], b["kind"]); kinds[k][0] += same; kinds[k][1] += 1
    for p in real:
        same = d[where["real/" + p["leak_id"]]] == d[where["real/" + p["safe_id"]]]
        k = ("real", p["set"], p["kind"]); c["real"][0] += same; c["real"][1] += 1; kinds[k][0] += same; kinds[k][1] += 1
    for k, (s, n) in c.items(): print(f"   {k}: {s} of {n} leak/safe pairs have identical input")
    for k, (s, n) in sorted(kinds.items()):
        if s: print("     ", *k, f"{s} of {n}")
