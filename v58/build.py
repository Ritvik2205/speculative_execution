#!/usr/bin/env python3
"""Build v58 (v58/SPEC.md): rows for "does this victim code leak through a conditional branch?"

    python3 -m v58.build            # oracle/build/v58/{train,test,test_mix}.jsonl, v58/manifest.json
    python3 -m v58.gate             # v58/REPORT.md

Inputs are the hardware results in the repository, the Revizor archive, and the local Debian assembly.
"""
from __future__ import annotations

import collections
import concurrent.futures as cf
import hashlib
import json
import random
import re
from pathlib import Path

from gen import chain as C
from gen import counterfactual as CF
from gen.synth.spectector_gadgets import render_spec_gate_tainted
from oracle.harness.func import census, corpus
from oracle.revizor.scripts.flake_rerun import verdict
from realworld.asm import extract_named_functions
from v57 import neardup
from v58 import scan, text

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "oracle/build/v58"
SEED = 20261224
MAX_PARENTS, MAX_ORDINARY, MAX_LOOKALIKE, TEST_SHARE = 3, 200, 100, 0.2
HELD_PACKAGES = {"sqlite3", "bash", "xz-utils", "procps", "gawk", "gzip", "diffutils"}
RESULTS = ROOT / "oracle/harness/pointer/results"
GATED = ROOT / "oracle/build"
RUNS = [f"{RESULTS}/template_gen1_261221/bodies.jsonl:{GATED}/gated_gen_v2/relift_batch1.jsonl",
        f"{RESULTS}/template_gen2_261221/bodies.jsonl:{GATED}/gated_gen_v3/batch2.jsonl",
        f"{RESULTS}/template_batch3_newchain/bodies.jsonl:{GATED}/gated_gen_v3/batch3_newchain.jsonl"]
# one family per chain, all on one boot; it repeats the pilot's 30 chains, so the pilot is not read
CF_RUN = "counterfactual_allchains"
CF_FAMILIES, CF_RESULTS = GATED / "counterfactual_v1/allchains.jsonl", RESULTS / CF_RUN / "families.jsonl"
REVIZOR = ROOT / "oracle/revizor/results/v1_topup"
ARCHIVE = Path.home() / "specexec-archive/i5"
FROZEN = ROOT / "oracle/audit/frozen/pht_r6/verified_set.jsonl"
FROZEN_PAIRS = [ROOT / "eval/pairs/data/pairs_hw.jsonl", ROOT / "eval/pairs/data/pool2/pairs_hw_pool2.jsonl"]
FUNCS = GATED / "func_v1"
VICTIMS = [GATED / "v58_victims", GATED / "v58_victims2"]                   # hand-written victims: small, then of ordinary size
VICTIM_RUNS = [(ROOT / "oracle/harness/func/results" / d, f) for d, f in
               (("victims_v1", "functions.json"), ("victims_edits_v1", "edits.json"), ("victims_early_v1", "edits.json"),
                ("victims2_v1", "functions.json"), ("victims2_edits_v1", "edits.json"), ("victims2_early_v1", "edits.json"))]
CACHE = Path.home() / "specexec_realworld/debian_asm"
VIOLATION = re.compile(r"violation-\d+-\d+")
load = lambda p: [json.loads(l) for l in open(p) if l.strip()]


# ------------------------------------------------------------------ template
def gate_lines(body: list[str], reg: str, fenced: bool, fence: str = "") -> list[str]:
    """The program's lines after its entry label; `fence` is one of CF.GATE_FENCES."""
    c = render_spec_gate_tainted(body, attacker_reg=reg, fenced=fenced)
    ls = [m.group(1) for l in c.splitlines() if (m := C._ASM.match(l.strip()))]
    if fence:
        ls = [l.strip() for l in CF.gate_fence("\n".join(ls), fence).splitlines()]
    return ls[next(k for k, l in enumerate(ls) if l == "gadget:") + 1:]


def template_rows() -> list[dict]:
    leaks = CF.verified_leaks(RUNS)
    chain = {r["id"]: c["chain"] for r, c in zip(leaks, C.of_rows(leaks))}
    f = {r["id"]: r for r in load(CF_FAMILIES)}
    fams = [(f[r["family"]], r) for r in load(CF_RESULTS) if r["counts"]]
    parents = {f["id"] for f, _ in fams}
    by = collections.defaultdict(list)
    for r in leaks:
        if chain[r["id"]]:
            by[chain[r["id"]]].append(r)
    rng, rows = random.Random(SEED), []

    def row(ident, variant, label, body, reg, fenced, ch, core, run, fence=""):
        rows.append({"id": f"pht_v1/{ident}/{variant}", "stratum": "template", "kind": variant, "label": label,
                     "tier": "hardware", "cluster": "chain:" + hashlib.sha1(ch.encode()).hexdigest()[:12],
                     "core": core, "source": run, "bag": body, "raw": gate_lines(body, reg, fenced, fence)})

    for ch in sorted(by):
        rs = sorted(by[ch], key=lambda r: r["id"])
        rng.shuffle(rs)
        rs.sort(key=lambda r: r["id"] not in parents)               # stable: the family's parent first
        for r in rs[:MAX_PARENTS]:
            reg = r.get("attacker_reg", "r15")
            row(r["id"], "body", "LEAK", r["gated_body"], reg, False, ch, r["id"] in parents, r["run"])
            row(r["id"], "twin", "SAFE", r["gated_body"], reg, True, ch, r["id"] in parents, r["run"])
    for f, res in fams:
        for k, v in res["labels"].items():
            if {**CF.PREDICTED, **CF.GATE_FENCES}[k] == "leak" and v == "safe":
                continue                                            # "not recovered" is no safe label there
            gate = k in CF.GATE_FENCES
            row(f["id"], k, v.upper(), f["parent"] if gate else f["variants"][k]["body"], f["attacker_reg"], False,
                chain[f["id"]], True, CF_RUN, k if gate else "")
    return rows


# ------------------------------------------------------------------ revizor
def frozen_violations() -> set[str]:
    ids = {v["pair_id"] for v in load(FROZEN)}
    return {m for p in FROZEN_PAIRS for r in load(p) if r["pair_id"] in ids for m in VIOLATION.findall(json.dumps(r))}


def revizor_rows() -> list[dict]:
    plan, runs, rows, frozen = {}, collections.defaultdict(list), [], frozen_violations()
    for d in "abc":
        plan.update({(d, p["cell"]): p for p in load(REVIZOR / d / "plan.jsonl")})
        for r in load(REVIZOR / d / "runs.jsonl"):
            runs[d, r["cell"]].append(r["outcome"])
    for k, p in sorted(plan.items()):
        out = p["prior_runs"] + runs[k]
        v = verdict(out)
        if len(out) < 10 or v not in ("vulnerable", "mitigated"):
            continue
        src = (ARCHIVE / Path(p["asm"]).relative_to("/home/ritvik")).read_bytes()
        if hashlib.sha256(src).hexdigest() != p["asm_sha256"]:
            raise SystemExit(f"{p['asm']}: archive copy differs from the program that ran")
        raw = []
        for l in src.decode().splitlines():
            l = l.split("#", 1)[0].strip()
            if l and not l.startswith((".section", ".intel_syntax", ".macro.")) and not l.startswith(".test_case_exit"):
                raw.append(l)
        raw += [".test_case_exit:", "ret"]
        g = VIOLATION.search(p["group"]).group()
        rows.append({"id": f"revizor/{g}/{p['set']}/{p['variant']}", "stratum": "revizor", "kind": p["variant"],
                     "label": "LEAK" if v == "vulnerable" else "SAFE", "tier": "hardware", "cluster": g,
                     "frozen": g in frozen, "safe_scope": "the parent's 200 inputs, 10 runs",
                     "source": "v1_topup", "raw": raw})
    wrong = {r["cluster"] for r in rows if r["kind"] == "cf_wrong_path" and r["label"] == "LEAK"}
    for r in rows:                      # same program, same number of fences on both sides (SPEC, "Sampling")
        r["core"] = r["kind"].startswith("cf_") or r["kind"] == "original" or r["kind"] == "twin" and r["cluster"] in wrong
    return rows


# ------------------------------------------------------------------ authored
def with_line(text_: list[str], k: int, line: str) -> list[str]:
    """`line` directly before instruction k, after any label on it."""
    at = [i for i, l in enumerate(text_) if not l.endswith(":")]
    j = at[k] if k < len(at) else len(text_)
    return text_[:j] + ["\t" + line] + text_[j:]


def with_lines(text_: list[str], edits: list[dict]) -> list[str]:
    """Several inserted lines, the last place first, so earlier places keep their number."""
    for e in sorted(edits, key=lambda e: -e["before_insn"]):
        text_ = with_line(text_, e["before_insn"], e["new"])
    return text_


def authored_labels(result: dict) -> dict[tuple[str, str], str]:
    """{(program, variant): LEAK or SAFE} of a scored run. "No leak seen" gives no label."""
    out = {}
    for f in result.get("functions", ()):
        if f["result"] == "leak":
            out |= {(f["function"], "body"): "LEAK", (f["function"], "twin"): "SAFE"}
    for f in result.get("families", ()):
        if f["counts"]:
            out |= {(f["function"], "body"): "LEAK", (f["function"], "twin"): "SAFE"}
            out |= {(f["function"], k): v.upper() for k, v in f["labels"].items() if v in ("leak", "safe")}
    return out


def authored_rows() -> list[dict]:
    texts = {r["id"]: r for f in VICTIMS if (f / "functions.jsonl").exists() for r in load(f / "functions.jsonl")}
    label, job, source = {}, {}, {}
    core = set()                                      # programs with step B edits: fences on both sides
    for d, f in VICTIM_RUNS:
        if not (d / f).exists():
            continue
        jobs = {(j["function_id"], j["variant"]): j for j in json.loads((d / "jobs.json").read_text())["jobs"] if j["role"] is None}
        for k, v in authored_labels(json.loads((d / f).read_text())).items():
            if label.setdefault(k, v) != v:
                v = label[k] = "CONFLICT"             # two runs disagree: no label
            job[k], source[k] = jobs[k], d.name
            if f == "edits.json":
                core.add(k[0])
    keys = [k for k in sorted(label) if label[k] != "CONFLICT"]
    raw = {}
    for i, v in keys:
        t, e = texts[i]["text"], job[i, v].get("edit")
        n = sum(not l.endswith(":") for l in t)
        raw[i, v] = [t] if v == "body" else [with_lines(t, e if isinstance(e, list) else [e])] if e else \
            [with_line(t, k, "lfence") for k in range(n)]            # the twin's place is found by its bytes
    flat = [(k, t) for k in keys for t in raw[k]]
    found = {}
    for (k, t), c in zip(flat, corpus.assemble([t for _, t in flat])):
        if c and hashlib.sha256(c[0]).hexdigest() == job[k]["code_sha256"]:
            found.setdefault(k, t)
    if miss := [k for k in keys if k not in found]:
        raise SystemExit(f"authored rows whose text does not give the bytes that ran: {miss[:5]}")
    return [{"id": f"authored/{i}/{v}", "stratum": "authored", "kind": v, "label": label[i, v], "tier": "hardware",
             "cluster": "fn:" + texts[i]["function"], "source": source[i, v],
             # SPEC, "Sampling": the second set only, and without the lone entry fence
             "core": i in core and i.startswith("victims2:") and v != "fence_entry",
             "compiler": texts[i]["compiler"], "opt": texts[i]["opt"], "function": texts[i]["function"],
             "raw": found[i, v]} for i, v in keys]


# ------------------------------------------------------------------ compiled
def _census(batch):
    out = []
    for r, c in zip(batch, corpus.assemble([r["text"] for r in batch])):
        if c is None:
            continue
        ch, st = census.chains(c[0])
        if ch or st["truncated"]:
            out.append({**r, "kind": "excluded"})
            continue
        f = scan.feats(r["text"])
        if f["timer"] or f["flush"]:
            continue
        r["kind"] = "lookalike" if f["gated"] and not r["calls"] else "ordinary" if not f["gated"] else "gated_calls"
        out.append(r)
    return out


def clang_functions() -> list[dict]:
    rows = []
    for d in sorted(CACHE.glob("*-amd64-clangI-O?")):
        pkg, opt = re.match(r"(.+)-amd64-clangI-(O\d)$", d.name).groups()
        for p in sorted(d.rglob("*.s")):
            src = p.read_text(errors="replace").replace(".LBB", ".Lbb")      # corpus.clean drops gcc's debug .LBB
            for name, lines in extract_named_functions(src).items():
                v, edits = corpus.victim(lines, name)
                if v:
                    rows.append({"package": pkg, "function": name, "compiler": "clang", "opt": "-" + opt, "text": v,
                                 "calls": sum(".Lout_call" in l and ":" not in l for l in v)})
    return rows


def compiled_rows(ex) -> tuple[list[dict], list[dict]]:
    fs = [{**{k: r[k] for k in ("package", "function", "opt", "text", "calls")}, "compiler": "gcc"}
          for r in load(FUNCS / "functions.jsonl")] + clang_functions()
    kept = [r for o in ex.map(_census, [fs[i:i + 60] for i in range(0, len(fs), 60)]) for r in o]
    # a chain, or an unfinished analysis, in any build of a function excludes every build of it
    out = {(r["package"], r["function"]) for r in kept if r["kind"] == "excluded"}
    kept = [r for r in kept if (r["package"], r["function"]) not in out]
    rng = random.Random(SEED)
    rng.shuffle(kept)
    seen, rows, mix = set(), [], []
    n = collections.Counter()

    def make(r):
        h = hashlib.sha1("\n".join(r["text"]).encode()).hexdigest()[:10]
        return {"id": f"{r['compiler']}/{r['package']}/{r['function']}/{r['opt']}/{h}", "stratum": "compiled",
                "kind": r["kind"], "label": "SAFE", "tier": "assumed", "cluster": "pkg:" + r["package"],
                "source": "debian", "package": r["package"], "compiler": r["compiler"], "opt": r["opt"],
                "function": r["function"], "raw": r["text"]}

    # equal turns over optimisation levels
    lv = collections.defaultdict(list)
    for r in kept:
        lv[r["package"], r["compiler"], r["kind"], r["opt"]].append(r)
    turn = sorted(((i, k, r) for k, v in lv.items() for i, r in enumerate(v)), key=lambda t: (t[0], t[1]))
    for _, _, r in turn:
        if r["package"] in HELD_PACKAGES:
            if r["compiler"] == "gcc" and (r["package"], r["function"]) not in seen:     # one build per function
                seen.add((r["package"], r["function"]))
                mix.append(make(r))
            continue
        if r["kind"] == "gated_calls":            # a visible shape the census could not follow past a call
            continue
        key = (r["package"], r["compiler"], r["kind"])
        if n[key] < (MAX_LOOKALIKE if r["kind"] == "lookalike" else MAX_ORDINARY):
            n[key] += 1
            rows.append(make(r))
    return rows, mix


def leaking_functions() -> list[dict]:
    """The 16 functions of the real-function pairs, unfenced as shipped."""
    ids = {p["leak_id"].rsplit("/", 1)[0] for f in ("real_function_pairs.jsonl", "real_function_pairs_early.jsonl")
           for p in load(FUNCS / f)}
    seen, out = set(), []
    for r in sorted((r for r in load(FUNCS / "functions.jsonl") if r["id"] in ids), key=lambda r: r["id"]):
        k = (r["package"], r["function"])
        if k not in seen:
            seen.add(k)
            out.append({"id": "gcc/" + r["id"], "stratum": "compiled", "kind": "real_leak", "label": "LEAK",
                        "tier": "hardware", "cluster": "pkg:" + r["package"], "source": "func_v1",
                        "package": r["package"], "function": r["function"], "compiler": "gcc", "opt": r["opt"],
                        "raw": r["text"]})
    return out


# ------------------------------------------------------------------ split
def split(rows: list[dict]) -> None:
    """row["split"] from whole clusters, about TEST_SHARE of the clusters of each stratum."""
    for st in ("template", "revizor", "authored", "compiled"):
        rs = [r for r in rows if r["stratum"] == st]
        parent = {r["cluster"]: r["cluster"] for r in rs}

        def find(c):
            while parent[c] != c:
                c = parent[c]
            return c

        if st == "revizor":                       # programs with near-equal opcode bags stay together
            ids = neardup.clusters([{"sequence": r["text"], "arch": "x86_64", "group": r["cluster"]} for r in rs])
            first: dict[int, str] = {}
            for r, i in zip(rs, ids):
                a, b = find(first.setdefault(i, r["cluster"])), find(r["cluster"])
                parent[max(a, b)] = min(a, b)
        comp = collections.defaultdict(set)
        for r in rs:
            comp[find(r["cluster"])].add(r["cluster"])
        # programs of the frozen test set are test; core and other chains are drawn separately
        core = {find(r["cluster"]) for r in rs if r.get("core")}
        test = {find(r["cluster"]) for r in rs if r.get("frozen")}
        if not test:
            for part in (sorted(core), sorted(set(comp) - core)):
                test |= set(random.Random(SEED).sample(part, round(TEST_SHARE * len(part))))
        for r in rs:
            r["split"] = "test" if find(r["cluster"]) in test else "train"


def main():
    drop: dict = collections.Counter()
    with cf.ProcessPoolExecutor(5) as ex:
        a, b, c = ex.submit(template_rows), ex.submit(revizor_rows), None
        c, mix = compiled_rows(ex)
        mix += leaking_functions()
        rows = a.result() + b.result() + authored_rows() + c
    for part, intel in (([r for r in rows + mix if r["stratum"] != "revizor"], False),
                        ([r for r in rows if r["stratum"] == "revizor"], True)):
        for r, t in zip(part, text.normalise([r["raw"] for r in part], intel)):
            r["text"] = t
    bodies = [r for r in rows if r["stratum"] == "template"]
    for r, t in zip(bodies, text.normalise([r["bag"] for r in bodies])):
        r["bag"] = t
    ok = []
    labels = collections.defaultdict(set)
    for r in rows:
        if r["text"]:
            labels["\n".join(r["text"])].add(r["label"])
    seen = set()
    for r in rows:
        k = "\n".join(r["text"] or [])
        why = ("does not print" if not r["text"] else "conflicting label" if len(labels[k]) > 1 else
               "duplicate text" if k in seen else "")
        seen.add(k)
        if why:
            drop[r["stratum"], why] += 1
        else:
            ok.append(r)
    split(ok)
    # training rows whose opcode bag has a twin in test leave, with every other row of the same parent
    for st in ("compiled", "template", "authored"):
        tr, te = ([r for r in ok if r["stratum"] == st and r["split"] == s] for s in ("train", "test"))
        gone = {r["id"].rsplit("/", 1)[0] for r in twins_of(tr, te + (real_tests() if st == "authored" else []))}
        out = {id(r) for r in tr if r["id"].rsplit("/", 1)[0] in gone}
        drop[st, "near-duplicate of a test row"] += len(out)
        ok = [r for r in ok if id(r) not in out]
    OUT.mkdir(parents=True, exist_ok=True)
    man = {"seed": SEED, "dropped": {" / ".join(k): v for k, v in sorted(drop.items())}, "files": {}, "counts": {}}
    mix = [{**r, "split": "test_mix"} for r in mix if r["text"]]
    for name, rs in (("train", [r for r in ok if r["split"] == "train"]), ("test", [r for r in ok if r["split"] == "test"]),
                     ("test_mix", mix)):
        p = OUT / f"{name}.jsonl"
        p.write_text("".join(json.dumps({k: v for k, v in r.items() if k != "raw"}) + "\n" for r in rs))
        man["files"][name] = {"rows": len(rs), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
        man["counts"][name] = {" ".join(k): v for k, v in sorted(collections.Counter(
            (r["stratum"], r["label"], r["kind"], r.get("compiler", "")) for r in rs).items())}
    (ROOT / "v58/manifest.json").write_text(json.dumps(man, indent=1) + "\n")
    print(json.dumps(man, indent=1))


def real_tests() -> list[dict]:
    """Both sides of the real-function pairs."""
    return [{"text": t} for p in ("real_function_pairs.jsonl", "real_function_pairs_early.jsonl")
            for r in load(FUNCS / p) for t in (r["leak"], r["safe"])]


def twins_of(a: list[dict], b: list[dict], t: float = 0.8) -> list[dict]:
    """Rows of `a` whose opcode bag has Jaccard >= t with some row of `b`."""
    B = sorted(((sum(x.values()), x) for x in (neardup.opcodes(r.get("bag") or r["text"]) for r in b)), key=lambda s: s[0])
    sizes = [s for s, _ in B]
    import bisect
    out = []
    for r in a:
        x = neardup.opcodes(r.get("bag") or r["text"])
        n = sum(x.values())
        if any(neardup.jaccard(x, y) >= t for _, y in B[bisect.bisect_left(sizes, t * n):bisect.bisect_right(sizes, n / t)]):
            out.append(r)
    return out


if __name__ == "__main__":
    main()
