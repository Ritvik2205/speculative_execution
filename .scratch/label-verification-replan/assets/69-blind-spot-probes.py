"""Probes for ticket 69, built from the v58 test part only. Labels are by analysis (census chain), not hardware.

    python3 69-blind-spot-probes.py build DIR        # DIR/probes.jsonl
    python3 69-blind-spot-probes.py report DIR       # needs DIR/p_s{0..9}.jsonl from v58/detect/score_gine.py
"""
import collections, json, random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
import numpy as np
from oracle.harness.func import corpus as C
from v58 import gate
from v58.detect import analysis as A, data as D

R64 = "rax rbx rcx rdx rsi rdi r8 r9 r10 r11 r12 r13 r14 r15 rbp".split()
MEM = re.compile(r"\(([^)]*)\)")
isl = lambda l: l.rstrip().endswith(":")
fenced = lambda t: any("fence" in l for l in t)


def chains(texts):
    return [None if c is None else A.open_chains(c[0]) for c in C.assemble(texts)]


def build(d):
    rng = random.Random("probe69")
    te, out = D.rows("test"), []
    add = lambda p, base, kind, t, **k: out.append({"id": f"{p}|{base}|{kind}", "sequence": t, "arch": "x86_64", "label": "SAFE",
                                                    "probe": p, "base": base, "kind": kind, **k})
    comp = [r for r in te if r["stratum"] == "compiled"]
    for r in rng.sample([r for r in comp if r["kind"] == "ordinary"], 150) + [r for r in comp if r["kind"] == "lookalike"]:
        t = r["text"]; pos = [i for i, l in enumerate(t) if not isl(l)]
        add("A", r["id"], "plain", t, src=r["kind"], cluster=r["cluster"])
        for k, i in (("entry", pos[0]), ("middle", pos[len(pos) // 2]), ("end", pos[-1])):
            add("A", r["id"], k, t[:i] + ["\tlfence"] + t[i:], src=r["kind"], cluster=r["cluster"])
    n = collections.Counter()
    for r in te:
        if r["stratum"] != "authored" or r["kind"] != "body":
            continue
        t = r["text"]; cand = []
        for i, l in enumerate(t):
            m = MEM.search(l)
            if isl(l) or not m or l.split()[0].startswith(("lea", "nop")):
                continue
            for old in re.findall(r"%(\w+)", m.group(1)):
                if old in R64:
                    for new in R64:
                        if new != old:
                            inner = m.group(1).replace("%" + old, "%" + new)
                            cand.append((i, t[:i] + [l[:m.start(1)] + inner + l[m.end(1):]] + t[i + 1:]))
        c = chains([t] + [x for _, x in cand])
        n["bodies"] += 1
        if not c[0]:
            n["no chain seen in body"] += 1
            continue
        cut = [x for (_, x), v in zip(cand, c[1:]) if v == 0]
        keep = [x for (_, x), v in zip(cand, c[1:]) if v is not None and v >= c[0]]
        if not cut or not keep:
            n["no cut or no control"] += 1
            continue
        add("B", r["id"], "body", t, cluster=r["cluster"])
        for k, xs in (("cut", cut), ("control", keep)):
            for j, x in enumerate(rng.sample(xs, min(5, len(xs)))):
                add("B", r["id"], f"{k}{j}", x, cluster=r["cluster"])
    for r in D.load(D.OUT / "test.jsonl"):
        if r["stratum"] == "authored" and not D.used(r) and r["kind"] == "body":
            add("C", r["id"], "body", r["text"], cluster=r["cluster"])
    (Path(d) / "probes.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
    print(dict(n), collections.Counter((x["probe"], re.sub(r"\d", "", x["kind"])) for x in out))


def report(d):
    P = [json.loads(l) for l in open(Path(d) / "probes.jsonl")]
    S = [{r["id"]: r["score"] for r in map(json.loads, open(Path(d) / f"p_s{s}.jsonl"))} for s in range(10)]
    g = collections.defaultdict(list)
    for x in P:
        g[x["probe"], x.get("src", ""), re.sub(r"\d", "", x["kind"])].append(x)
    for k, v in g.items():
        a = np.array([[s[x["id"]] for x in v] for s in S])
        print(k, "rows", len(v), "clusters", len({x["cluster"] for x in v}), "median %.3f  share>0.5 %.3f  per seed %s" % (
            np.median(a), (a > .5).mean(), [round(float(z), 2) for z in (a > .5).mean(1)]))
    b = collections.defaultdict(dict)
    for x in P:
        if x["probe"] == "B":
            b[x["base"]][x["kind"]] = x
    cl = collections.defaultdict(list)
    for base, v in b.items():
        L = [x for k, x in v.items() if not k.startswith("cut")]; c = [x for k, x in v.items() if k.startswith("cut")]
        ctl = [x for x in L if x["kind"] != "body"]
        cl[v["body"]["cluster"]].append((np.mean([[s[v["body"]["id"]] > s[y["id"]] for y in c] for s in S]),
                                         np.mean([[s[x["id"]] > s[y["id"]] for x in ctl for y in c] for s in S])))
    M = [np.mean(v, 0) for v in cl.values()]
    print("B pairs, mean over functions: body above cut %.3f, control above cut %.3f" % tuple(np.mean(M, 0)))
    for c, m in zip(cl, M):
        print("   ", c, m.round(2))
    # can opcode counts name the source among unfenced rows? fitted on train, scored on test
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.feature_extraction import DictVectorizer
    from sklearn.metrics import roc_auc_score
    q = {s: [r for r in D.rows(s) if r["stratum"] in ("authored", "compiled") and not fenced(r["text"])] for s in ("train", "test")}
    f = lambda rs: [{k: v / len(o) for k, v in collections.Counter(o).items()} for r in rs for o in [gate.ops(r)]]
    dv = DictVectorizer(sparse=False).fit(f(q["train"]))
    y = {s: [r["stratum"] == "authored" for r in q[s]] for s in q}
    m = HistGradientBoostingClassifier(random_state=0, class_weight="balanced").fit(dv.transform(f(q["train"])), y["train"])
    print("source from opcode shares, unfenced rows: AUROC %.3f" % roc_auc_score(y["test"], m.predict_proba(dv.transform(f(q["test"])))[:, 1]))


{"build": build, "report": report}[sys.argv[1]](sys.argv[2])
