"""Would one-feature rules separate the authored core with chain cuts added, if every edit behaved as predicted?
Not labels. Also re-applies every edit to the source text and compares the bytes with the staged program.

    python3 69-cuts-predicted-check.py <functions.jsonl> <stage_cuts>
"""
import collections, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from oracle.harness.func import corpus as C, stage_func as F
from v58 import gate as G, text
from v58.build import OUT, load
from v58.detect.analysis import open_chains

src = {r["id"]: r["text"] for r in map(json.loads, open(sys.argv[1]))}
jobs = [j for j in json.loads((Path(sys.argv[2]) / "jobs.json").read_text())["jobs"] if j["role"] is None and j["variant"] != "twin"]
raw = []
for j in jobs:
    t = list(src[j["function_id"]])
    if e := j["edit"]:
        k = F.insn_lines(t)[e["insn"]]
        assert t[k].strip() == e["old"] and e["old"].split()[0] == e["new"].split()[0], j["id"]
        t[k] = "\t" + e["new"]
    raw.append(t)
codes = C.assemble(raw)
assert all(hashlib.sha256(c[0]).hexdigest() == j["code_sha256"] for c, j in zip(codes, jobs)), "bytes differ from the stage"
print(len(jobs), "programs: one register edit re-applied, same bytes as staged")
o = collections.defaultdict(list)
for c, j in zip(codes, jobs):
    o[j["variant"]].append(open_chains(c[0]))
print("open chains, share of programs with none:", {k: round(sum(x == 0 for x in v) / len(v), 2) for k, v in o.items()})
rows = {s: load(OUT / f"{s}.jsonl") for s in ("train", "test")}
split = {r["cluster"]: s for s in rows for r in rows[s] if r["stratum"] == "authored"}
core = {s: [r for r in rows[s] if r["stratum"] == "authored" and r.get("core") and r["kind"] != "mask_wide"] for s in rows}
cut = {j["function_id"] for j in jobs if j["variant"].startswith("cut")}
new = [(j, t) for j, t in zip(jobs, text.normalise(raw)) if t and j["variant"] != "body" and j["function_id"] in cut]
for j, t in new:
    cl = "fn:" + j["distinct"].split(":")[-1]
    core[split[cl]].append({"text": t, "label": j["predicted"].upper(), "kind": j["variant"], "cluster": cl})
free = lambda rs: [r for r in rs if not any("fence" in l for l in r["text"])]
for name, f in (("authored core with cuts", lambda x: x), ("its rows without a fence", free)):
    a, b = f(core["train"]), f(core["test"])
    print(name, {s: dict(collections.Counter(r["label"] for r in x)) for s, x in (("train", a), ("test", b))},
          {k: round(v, 3) for k, v in G.rules(a, b).items()})
