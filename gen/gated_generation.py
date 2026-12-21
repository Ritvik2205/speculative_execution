#!/usr/bin/env python3
"""Verifier-gated generation, Mac side (ticket 62, "Verifier-gated generation").

Existing generators (no new model work) supply candidate bodies; each one is
put through the approved sure-gadget gate as far as the emulator can take it:

  1. body rules (prereg 2026-12-20 (second), item 4);
  2. render into the PHT template pht_v1 (render_spec_gate_tainted) and compile
     with the template's clang;
  3. planted-pointer lift (pointer-lift) with broken training inputs dropped
     (revizor-lift's drop_broken_training);
  4. attacker-off render (attacker=False) must NOT be wrappable -- otherwise the
     body leaks without the attacker's index and is an escape, not a gadget;
  5. distinct by canonical core (gen/minimality_gate.canonical_core).

Hardware (template leak at 10/10, fenced twin clean, null-body controls) is the
real gate and runs on the i5 later; this script only stages candidates and
measures how many get that far. Benign windows and random tokens get the same
attacker-register search as generated bodies (up to 6 candidates, any one
counts), so the generator's yield is read against them, never alone.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for _p in (ROOT, ROOT / "gen", ROOT / "spec", ROOT / "v54"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

VERSION = "gated-gen@1"
ATT = "r15"

_FORBID = [
    (re.compile(r"^\s*(call|ret|syscall|sysenter|sysret|int\b|int3|into|rdtscp?|rdpmc|cpuid|"
                r"[lms]fence|hlt|ud2|iret|wrmsr|rdmsr|clflush|prefetch)", re.I), "forbidden instruction"),
    (re.compile(r"^\s*j[a-z]*\s+\*", re.I), "indirect jump"),
    (re.compile(r"^\s*(push|pop|enter|leave)", re.I), "stack instruction"),
]
_SP = r"%(rsp|esp|sp|spl|rbp|ebp|bp|bpl)\b"
_NOWRITE = re.compile(r"^\s*(cmp|test|bt\b|ucomis|comis|push)", re.I)
_SYMBOL = re.compile(r"(?:^|[\s,$(])(?!\.L)([A-Za-z_][\w.]*)(?=\s*(?:\(|$|,))")
_LABEL_DEF = re.compile(r"^(\.L[\w.]+):$")
_JUMP = re.compile(r"^\s*j[a-z]+\s+(\S+)$", re.I)


def body_rules(body: list[str]) -> str:
    """'' when the body passes item 4's rules, else the rule broken."""
    labels = {m.group(1) for l in body if (m := _LABEL_DEF.match(l.strip()))}
    for raw in body:
        s = raw.split("#", 1)[0].strip()
        if not s or _LABEL_DEF.match(s):
            continue
        for rx, why in _FORBID:
            if rx.search(s):
                return f"{why}: {s!r}"
        parts = s.split(None, 1)
        ops = parts[1] if len(parts) > 1 else ""
        if (m := _JUMP.match(s)):
            if m.group(1) not in labels:
                return f"jump out of the body: {s!r}"
            continue
        dest = ops.rsplit(",", 1)[-1].strip() if ops else ""
        if re.fullmatch(_SP, dest) and not _NOWRITE.match(s):
            return f"writes %rsp/%rbp: {s!r}"
        if parts[0].startswith(("xchg", "xadd", "cmpxchg")) and re.search(_SP, ops):
            return f"writes %rsp/%rbp: {s!r}"
        for sym in _SYMBOL.findall(" " + ops):
            if not sym.startswith("%"):
                return f"memory outside the world (symbol {sym!r}): {s!r}"
    return ""


def candidates(body: list[str]) -> list[list[str]]:
    """Attacker-canonical variants (attacker register = %r15)."""
    from attacker_reg import attacker_candidates, to_attacker_canonical
    if any(re.search(r"%r15[dwb]?\b", l) for l in body):
        return [body]
    cs = attacker_candidates(body, cells=True)[:6]
    return [to_attacker_canonical(body, c) for c in cs] or [body]


def gate_one(body: list[str]) -> dict:
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.harness.pointer import lift as PL
    from oracle.harness.pointer.lift_revizor import compile_template, drop_broken_training
    from oracle.harness.pointer import fast_trace
    fast_trace.install()                     # identical traces, ~5x faster (fast_trace.selftest)
    why = body_rules(body)
    if why:
        return {"status": "rule", "reason": why}
    asm, err = compile_template(render_spec_gate_tainted(body, attacker_reg=ATT))
    if asm is None:
        return {"status": "compile", "reason": err[:300]}
    res = PL.lift_text(asm)
    if res["status"] != "wrappable":
        return {"status": "abstain", "reason": res.get("reason")}
    res = drop_broken_training(asm, res)
    if res["status"] != "wrappable":
        return {"status": "abstain", "reason": res.get("reason")}
    off, err = compile_template(render_spec_gate_tainted(body, attacker_reg=ATT, attacker=False))
    if off is None:
        return {"status": "compile", "reason": "attacker-off: " + err[:300]}
    if PL.lift_text(off)["status"] == "wrappable":
        return {"status": "escape", "reason": "attacker-off render is wrappable"}
    return {"status": "wrappable", "lift": res}    # full record: the template stage needs it


def gate_window(job):
    cond, wid, body = job
    out = {"cond": cond, "wid": wid, "body": body, "tries": []}
    best = None
    for cb in candidates(body):
        try:
            r = gate_one(cb)
        except Exception as e:                # a tool crash (e.g. llvm-objcopy SIGTRAP) costs one try, not the run
            r = {"status": "tool_error", "reason": f"{type(e).__name__}: {e}"[:300]}
        out["tries"].append({"status": r["status"], "reason": r.get("reason")})
        if r["status"] == "wrappable":
            from minimality_gate import canonical_core
            best = {**r, "gated_body": cb, "canonical": canonical_core(cb)}
            break
    order = ["wrappable", "escape", "abstain", "compile", "rule", "tool_error"]
    out["status"] = best["status"] if best else min((t["status"] for t in out["tries"]),
                                                     key=order.index)
    if best:
        out.update(best)
    return out


def build_jobs(gens, n, seed, temperature):
    import eval_gate_controls as ec
    ec.VICTIM = "tainted"
    ns = argparse.Namespace(gen=gens, n=n, seed=seed, target_len=None, temperature=temperature,
                            mit=None)
    jobs = ec.build_jobs(ns)
    # build_jobs expands benign windows into attacker candidates; we do our own
    # expansion, so fold those back to one raw window per id.
    seen, out = set(), []
    for tag, body in jobs:
        cond, _, wi = tag.partition("#")
        if cond in ("benign_raw", "benign_slot") and wi:
            continue          # replaced below by the un-expanded windows
        if cond == "benign_slot_jcc":
            if (cond, wi) in seen:
                continue
            seen.add((cond, wi))
        out.append((cond, wi or str(len(out)), body))
    rng = random.Random(seed)
    lens = [max(len(b), 4) for c, _, b in out if c.startswith("gen:")] or [20]
    for i, w in enumerate(ec.benign_windows([rng.choice(lens) for _ in range(n)], rng)):
        out.append(("benign_raw", str(i), w))
    # benign_slot_jcc rows are already realised through the slot stream with the
    # attacker as %r15; keep them as they are.
    return out


_TOK_FORBID = re.compile(r"^(call|ret|syscall|sysenter|sysret|int|int3|into|rdtscp?|rdpmc|cpuid|"
                         r"[lms]?fence|hlt|ud2|iret|wrmsr|rdmsr|clflush|prefetch|push|pop|enter|leave|"
                         r"xbegin|xend|xabort|loop|bl|blr|br|b)\w*$", re.I)
_TOK_JUMP = re.compile(r"^j[a-z]+$", re.I)


def body_rule_token_ids(m) -> list[int]:
    """Vocabulary ids whose realisation always breaks item 4's body rules."""
    bad = []
    for i, t in enumerate(m.vocab.itos):
        if t == "<SSP>":
            bad.append(i)
            continue
        if t.startswith("<") or not t.strip():
            continue
        op, *ops = t.split()
        if _TOK_FORBID.match(op) or "<fn>" in ops:
            bad.append(i)
        elif _TOK_JUMP.match(op) and ops and ops[0] != "<sym>":
            bad.append(i)          # indirect jump
        elif "<sym>" in ops and not _TOK_JUMP.match(op):
            bad.append(i)          # symbol memory outside the world
    return bad


def load_constrained(path):
    """Generator with the body-rule tokens added to its x86 disallow mask
    (constrained decoding; the weights are untouched)."""
    import torch
    import eval_gate_controls as ec
    m, gd = ec._load_gen(path)
    extra = body_rule_token_ids(m)
    cur = set(int(i) for i in m._arch_disallow["x86_64"].tolist())
    m._arch_disallow["x86_64"] = torch.tensor(sorted(cur | set(extra)), dtype=torch.long)
    return m, gd, len(extra)


def build_jobs_v2(gens, n_gen, n_benign, seed, temperature, realizer_gen):
    """Constrained samples from each generator, plus benign windows realised
    through the plain realiser (the pilot's best source), plus null/reference."""
    import eval_gate_controls as ec
    from isa_spec import load_engine
    from asm_tokenizer import AsmTokenizer
    jobs = [("empty", "0", []), ("nop8", "0", ["nop"] * 8), ("reference", "0", list(ec.REF))]
    info = {}
    for ck in gens:
        m, gd, k = load_constrained(ck)
        realizer = gd.Realizer(gd.load_spec("x86_64.json"), seed=seed)
        tag = "gen+mask:" + Path(ck).stem
        info[tag] = {"masked_tokens": k}
        kw = {"mit": "leak"} if getattr(m.vocab, "mit_id", None) else {}
        for i in range(n_gen):
            toks = m.sample(ec.CLS, "x86_64", temperature=temperature, top_k=20, **kw)
            jobs.append((tag, str(i), realizer.realize_sequence(toks)))
    m, gd = ec._load_gen(realizer_gen)
    realizer = gd.Realizer(gd.load_spec("x86_64.json"), seed=seed + 1)
    tk = AsmTokenizer(load_engine("x86_64.json"))
    vocab = set(m.vocab.itos)
    rng = random.Random(seed)
    for i, w in enumerate(ec.benign_windows([rng.randint(8, 40) for _ in range(n_benign)], rng)):
        toks = [t for t in (tk.normalize(x) for x in w) if t and t in vocab]
        jobs.append(("benign_realized", str(i), realizer.realize_sequence(toks)))
    return jobs, info


def table(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["cond"]].append(r)
    hdr = ("| source | n | pass rules | wrappable | escape | distinct cores | wrappable/n |\n"
           "|---|---|---|---|---|---|---|\n")
    lines = []
    for c in sorted(by):
        rs = by[c]
        n = len(rs)
        rule_ok = sum(r["status"] != "rule" for r in rs)
        w = [r for r in rs if r["status"] == "wrappable"]
        esc = sum(r["status"] == "escape" for r in rs)
        d = len({r["canonical"] for r in w})
        lines.append(f"| {c} | {n} | {rule_ok} | {len(w)} | {esc} | {d} | {len(w)/n:.2f} |")
    return hdr + "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gen", nargs="*", default=[str(ROOT / "gen/generator_indexed_v3.pt"),
                                                 str(ROOT / "gen/generator_expanded.pt")])
    ap.add_argument("--n", type=int, default=60, help="samples per generator")
    ap.add_argument("--n-benign", type=int, default=0,
                    help=">0: gated-gen@2 run (constrained decoding + realised benign)")
    ap.add_argument("--realizer-gen", default=str(ROOT / "gen/generator_indexed_v3.pt"))
    ap.add_argument("--seed", type=int, default=20261220)
    ap.add_argument("--temperature", type=float, default=1.0)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--out", required=True)
    ap.add_argument("--resume", action="store_true")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    global VERSION
    info = {}
    if a.n_benign:
        VERSION = "gated-gen@3"
        jobs, info = build_jobs_v2(a.gen, a.n, a.n_benign, a.seed, a.temperature, a.realizer_gen)
    else:
        jobs = build_jobs(a.gen, a.n, a.seed, a.temperature)
    print(info, flush=True)
    print(f"{len(jobs)} candidate windows", flush=True)
    rows = []
    path = out / "gated.jsonl"
    if a.resume and path.exists():           # same seed => same job list; skip windows already written
        rows = [json.loads(l) for l in open(path)]
        done = {(r["cond"], r["wid"]): r["body"] for r in rows}
        bad = [j for j in jobs if (j[0], j[1]) in done and done[(j[0], j[1])] != j[2]]
        if bad:
            sys.exit(f"resume: {len(bad)} written windows differ from the rebuilt job list (seed/args changed?)")
        jobs = [j for j in jobs if (j[0], j[1]) not in done]
        print(f"resume: {len(done)} done, {len(jobs)} left", flush=True)
    with cf.ProcessPoolExecutor(a.jobs) as ex, open(path, "a" if a.resume else "w") as f:
        for r in ex.map(gate_window, jobs, chunksize=1):
            r["version"] = VERSION
            f.write(json.dumps(r) + "\n")
            f.flush()
            rows.append(r)
    md = table(rows)
    (out / "GATED.md").write_text(
        f"# Verifier-gated generation, Mac side ({VERSION})\n\nseed {a.seed}, n={a.n}/source, "
        f"T={a.temperature}, gens={[Path(g).name for g in a.gen]}, n_benign={a.n_benign}, {info}. "
        "Emulator only: hardware not run.\n\n"
        + md + "\n")
    print(md)
    ctl = {r["cond"]: r["status"] for r in rows if r["cond"] in ("empty", "nop8", "nop32", "reference")}
    print("controls:", ctl)
    return 0


if __name__ == "__main__":
    sys.exit(main())
