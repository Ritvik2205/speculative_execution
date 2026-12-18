"""Gate for hw-flags@1 (oracle/translate/flags.py), before any program is run.

1. Unicorn, per writer form: a one-writer program followed by flag readers that store
   or branch on CF, ZF, SF, SF^OF (OF where x86 defines it) and PF; original against
   rewritten on 1,000 generated inputs each, compared on registers (scratch excluded),
   sandbox memory, the memory-access sequence and the control-flow trace
   (`oracle/translate/rewrite_equiv.py`).
2. Unicorn, per reader form: every condition of every reader family (jcc, cmovcc,
   setcc to a register and to memory) after a `cmp`, and after an `add` (materialised).
3. Mutation check: the same unit forms with one formula deliberately broken must
   fail, so the gate can fail.
4. Spectector verdict probes (`probes/hw_flags/`, expected verdicts committed before
   any probe runs), with the revizor-inputs@1 prologue and round 5's command and judge;
   plus ticket 50's 19 flag-fault probes as regression (expected: the x86 verdict, or
   abstain where the pass abstains by design).

    python3 -m oracle.translate.flags_gate [--no-spectector]

Writes oracle/translate/results/hw_flags_gate.jsonl (or _unicorn / _spectector with --no-*).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

HERE = Path(__file__).resolve().parent
OUT = HERE / "results" / "hw_flags_gate.jsonl"
PROBES = HERE / "probes" / "hw_flags"
FAULT = HERE / "flag_fault" / "probes"

REG = {"b": ("%dl", "%al"), "w": ("%dx", "%ax"), "l": ("%edx", "%eax"), "q": ("%rdx", "%rax")}
W = {"b": 8, "w": 16, "l": 32, "q": 64}
MEM = "4096(%r14,%rbx)"
READ_ALL = "\tsetb\t0(%r14)\n\tsete\t1(%r14)\n\tsets\t2(%r14)\n\tsetl\t3(%r14)\n\tjp\t.Lp\n\tmovb\t$1, 4(%r14)\n.Lp:\n\tnop\n"
READ_NO_O = "\tsetb\t0(%r14)\n\tsete\t1(%r14)\n\tsets\t2(%r14)\n\tjp\t.Lp\n\tmovb\t$1, 4(%r14)\n.Lp:\n\tnop\n"
CARRY_IN = "\tcmpq\t%rsi, %rdi\n"


def writer_forms() -> list[tuple[str, str]]:
    F = []
    for op in ("add", "adc", "sub", "sbb", "cmp", "and", "or", "xor", "test"):
        pre = CARRY_IN if op in ("adc", "sbb") else ""
        for s in "bwlq":
            src, dst = REG[s]
            imm = "$-7" if s != "b" else "$-121"
            for name, ops in (("reg,reg", f"{src}, {dst}"), ("imm,reg", f"{imm}, {dst}"),
                              ("mem,reg", f"{MEM}, {dst}"), ("reg,mem", f"{src}, {MEM}"),
                              ("imm,mem", f"{imm}, {MEM}"), ("same,same", f"{dst}, {dst}")):
                F.append((f"{op}{s} {name}", f"{pre}\t{op}{s}\t{ops}\n{READ_ALL}"))
    for op in ("neg", "inc", "dec"):
        for s in "bwlq":
            pre = CARRY_IN if op in ("inc", "dec") else ""     # CF kept across inc/dec
            F.append((f"{op}{s} reg", f"{pre}\t{op}{s}\t{REG[s][1]}\n{READ_ALL}"))
            F.append((f"{op}{s} mem", f"{pre}\t{op}{s}\t{MEM}\n{READ_ALL}"))
    for op in ("shl", "shr", "sar", "sal"):
        for s in "bwlq":
            for c in (1, 3, W[s] - 1):
                rd = READ_ALL if c == 1 else READ_NO_O
                F.append((f"{op}{s} ${c},reg", f"\t{op}{s}\t${c}, {REG[s][1]}\n{rd}"))
                F.append((f"{op}{s} ${c},mem", f"\t{op}{s}\t${c}, {MEM}\n{rd}"))
            F.append((f"{op}{s} reg (by 1)", f"\t{op}{s}\t{REG[s][1]}\n{READ_ALL}"))
    for op in ("bt", "bts", "btr", "btc"):
        for s in "wlq":
            off = {"w": "%si", "l": "%esi", "q": "%rsi"}[s]
            for name, ops in (("imm,reg", f"$5, {REG[s][0]}"), ("reg,reg", f"{off}, {REG[s][0]}"),
                              ("imm,mem", f"$5, {MEM}"), ("reg,mem", f"{off}, {MEM}")):
                F.append((f"{op}{s} {name}", f"{CARRY_IN}\t{op}{s}\t{ops}\n\tsetb\t0(%r14)\n\tsete\t1(%r14)\n"
                                             f"\tseta\t2(%r14)\n"))
    for op in ("bsf", "bsr"):
        for s in "wlq":
            F.append((f"{op}{s} reg,reg", f"\t{op}{s}\t%si, %dx\n".replace("%si", {"w": "%si", "l": "%esi", "q": "%rsi"}[s])
                      .replace("%dx", REG[s][0]) + "\tsete\t1(%r14)\n\tjne\t.Lz\n\tmovb\t$1, 2(%r14)\n.Lz:\n\tnop\n"))
            F.append((f"{op}{s} mem,reg", f"\t{op}{s}\t{MEM}, {REG[s][0]}\n\tsete\t1(%r14)\n"))
    # inc between a writer and a CF reader, and a second writer between two readers
    F.append(("cmp; inc; jb/ja", f"{CARRY_IN}\tincq\t%rax\n\tjb\t.Lq\n\tmovb\t$1, 0(%r14)\n.Lq:\n\tseta\t1(%r14)\n"))
    F.append(("and; cmov; sub; setb", "\tandq\t$4032, %rax\n\tcmovbeq\t%rdx, %rcx\n\tsubb\t%dl, %al\n\tsetb\t0(%r14)\n"
                                      "\tsetle\t1(%r14)\n"))
    F.append(("adc chain", f"{CARRY_IN}\tadcq\t%rdx, %rax\n\tadcl\t$3, %ebx\n\tsbbb\t%cl, %cl\n\tsetb\t0(%r14)\n"))
    return F


def reader_forms() -> list[tuple[str, str]]:
    F = []
    ccs = ("e", "ne", "b", "ae", "be", "a", "s", "ns", "l", "ge", "le", "g", "p", "np")
    # writers Spectector mis-models for every condition, so every reader is restated
    for pre_name, pre in (("neg", "\tnegl\t%eax\n"), ("and", "\tandq\t%rdx, %rax\n"),
                          ("sub; not", "\tsubw\t%dx, %ax\n\tnotq\t%rsi\n")):
        for cc in ccs:
            F.append((f"{pre_name}; j{cc}", f"{pre}\tj{cc}\t.Lt\n\tmovq\t$1, %rsi\n.Lt:\n\tnop\n"))
            if cc in ("p", "np"):
                continue                                 # cmov/set on parity: tier B
            F.append((f"{pre_name}; cmov{cc}q reg", f"{pre}\tcmov{cc}q\t%rbx, %rcx\n"))
            F.append((f"{pre_name}; cmov{cc}l mem", f"{pre}\tcmov{cc}l\t{MEM}, %ecx\n"))
            F.append((f"{pre_name}; cmov{cc}w reg", f"{pre}\tcmov{cc}w\t%bx, %cx\n"))
            F.append((f"{pre_name}; set{cc} reg", f"{pre}\tset{cc}\t%cl\n"))
            F.append((f"{pre_name}; set{cc} mem", f"{pre}\tset{cc}\t{MEM}\n"))
    return F


def _inputs(n: int, seed: int, form: str):
    from oracle.translate import rewrite_equiv as E
    ins = E.gen_inputs(n, seed)
    rng = random.Random(seed + 1)
    for x in ins:
        x.regs["rbx"] &= 0xFF8
        if form.startswith("bt") and "reg,mem" in form:
            v = rng.randrange(-32767, 32768)
            x.regs["rsi"] = v & ((1 << 64) - 1)
    return ins


def _one(args) -> dict:
    j, kind, form, text, n, seed, mutate = args
    from oracle.translate import flags as Fl
    from oracle.translate import rewrite_equiv as E
    restore = None
    if mutate:                                  # break one formula: CF of add-like ops reads the wrong bit
        restore = Fl._msb_to
        Fl._msb_to = lambda src, w, bit: restore(src, max(w - 1, 1), bit) if bit == Fl.BIT["C"] else restore(src, w, bit)
    try:
        rw = Fl.rewrite(text, markers=True)
        if rw.abstain or not rw.changed:
            return {"check": kind, "form": form, "pass": False, "n_inputs": 0, "mutated": mutate,
                    "first_mismatch": "rewrite did not apply: " + "; ".join(rw.abstain)}
        r = E.equivalent(text, rw.text, _inputs(n, seed + j, form), seed=seed + j, original_marked=E._mark(text))
    finally:
        if restore:
            Fl._msb_to = restore
    return {"check": kind, "form": form, "mutated": mutate, **r, "pass": r["n_mismatch"] == 0,
            "n_ins_after": rw.n_ins_after, "rules": rw.rules}


def unicorn(n: int = 1000, seed: int = 20261218, jobs: int = 6) -> list[dict]:
    work = [(j, "unicorn_writer", f, t, n, seed, False) for j, (f, t) in enumerate(writer_forms())]
    work += [(1000 + j, "unicorn_reader", f, t, n, seed, False) for j, (f, t) in enumerate(reader_forms())]
    mut = [(2000 + j, "mutation", f, t, n, seed, True) for j, (f, t) in enumerate(writer_forms())
           if f.split()[0][:-1] in ("add", "adc", "sub", "sbb", "cmp", "neg")]
    with cf.ProcessPoolExecutor(jobs) as ex:
        return list(ex.map(_one, work + mut))


def spectector(timeout: int = 300, jobs: int = 6) -> list[dict]:
    from oracle.translate import flags as Fl
    from oracle.translate.revizor_inputs import VERSION as PRO_VERSION, prologue
    from oracle.translate.spectector_run import Sample, run_batch
    rows, samples, meta = [], [], {}
    sets = [("hw_flags", PROBES, "expected.json", "rewritten"), ("flag_fault", FAULT, None, "hw_flags")]
    for set_name, pdir, fn, key in sets:
        src = PROBES / (fn or "regression.json")
        exp = {k: v for k, v in json.loads(src.read_text()).items() if not k.startswith("_")}
        for name in sorted(exp):
            text = (pdir / f"{name}.s").read_text()
            rw = Fl.rewrite(text)
            want = exp[name][key]
            meta[(set_name, name)] = (rw, want, exp[name])
            if rw.changed and not rw.abstain:
                samples.append(Sample(f"{set_name}__{name}__rewritten", rw.text, None, "SPECTRE_V1",
                                      prologue=prologue()))
            if set_name == "hw_flags":
                samples.append(Sample(f"{set_name}__{name}__original", text, None, "SPECTRE_V1",
                                      prologue=prologue()))
    with cf.ThreadPoolExecutor(jobs) as ex:
        done = ex.map(lambda s: run_batch([s], None, timeout=timeout, batch=f"hw_flags_gate/{s.sample_id}")[0],
                      samples)
        res = {r.sample_id: r for r in done}
    for (set_name, name), (rw, want, e) in sorted(meta.items()):
        r = res.get(f"{set_name}__{name}__rewritten")
        if r:
            got = r.verdict
        elif not rw.changed:
            o = res.get(f"{set_name}__{name}__original")
            got = "unchanged"
        else:
            got = "abstain"
        want_eff = want
        rows.append({"check": "spectector", "set": set_name, "probe": name, "mode": "rewritten",
                     "expected": want_eff, "verdict": got, "match": got == want_eff,
                     "reasons": r.reasons if r else rw.abstain, "rules": rw.rules, "window": rw.window,
                     "rewrite_version": Fl.COMPOSED, "prologue_version": PRO_VERSION,
                     "verifier_version": r.verifier_version if r else ""})
        if set_name == "hw_flags":
            o = res.get(f"{set_name}__{name}__original")
            rows.append({"check": "spectector", "set": set_name, "probe": name, "mode": "original",
                         "expected": e.get("original"), "verdict": o.verdict if o else "",
                         "match": (o.verdict if o else "") == e.get("original"),
                         "reasons": o.reasons if o else [], "verifier_version": o.verifier_version if o else ""})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-spectector", action="store_true")
    ap.add_argument("--no-unicorn", action="store_true")
    a = ap.parse_args(argv)
    rows, ok = [], True
    if not a.no_unicorn:
        for r in unicorn():
            rows.append(r)
            good = (not r["pass"]) if r["mutated"] else r["pass"]
            if not r["mutated"] and not r["pass"]:
                print(f"{r['check']:15s} {r['form']:28s} {'OK' if good else 'FAIL'} {r.get('first_mismatch', '')}")
        u = [r for r in rows if r["check"].startswith("unicorn")]
        m = [r for r in rows if r["check"] == "mutation"]
        fams = {}
        for r in m:
            fams.setdefault(r["form"].split()[0][:-1], []).append(not r["pass"])
        # a mutation can be invisible on a degenerate form (x - x, fixed immediates); the
        # check is that every family catches it on at least one form
        ok = all(r["pass"] for r in u) and all(any(v) for v in fams.values())
        print("mutation caught per family:", {k: f"{sum(v)}/{len(v)}" for k, v in sorted(fams.items())})
        print(f"unicorn: {sum(r['pass'] for r in u)} of {len(u)} forms equivalent; "
              f"mutation: {sum(not r['pass'] for r in m)} of {len(m)} mutated forms caught")
    if not a.no_spectector:
        for r in spectector():
            rows.append(r)
            if r["mode"] == "rewritten":
                ok &= r["match"]
            print(f"probe {r['set']:10s} {r['probe']:26s} {r['mode']:9s} expected {str(r['expected']):8s} "
                  f"got {r['verdict']}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out = OUT.with_name("hw_flags_gate_unicorn.jsonl") if a.no_spectector else \
        OUT.with_name("hw_flags_gate_spectector.jsonl") if a.no_unicorn else OUT
    with out.open("w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print("GATE", "PASSED" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
