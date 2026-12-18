"""PHT round 5 inputs and report addendum: Spectector with hw-rewrites@1 (A0 + A1).

Prereg amendment 2026-12-18. Round 5 = round 4's inputs with Spectector's vote on
the V1 hardware programs replaced by `hw_spectector_r5.jsonl` (round 3's rows,
except programs the rewrite made readable, which were run again). Same voter as
rounds 3 and 4, not an extra one.

    python3 -m oracle.audit.round5 inputs      # spectector_round5.jsonl, pht_samples_round5.jsonl
    python3 -m oracle.audit.run --round 5 --phase b \\
        --spectector oracle/audit/inputs/spectector_round5.jsonl \\
        --harness oracle/audit/inputs/pointer_round4.jsonl \\
        --emulator oracle/audit/inputs/injected_broken.jsonl \\
        --samples oracle/audit/inputs/pht_samples_round5.jsonl \\
        --out oracle/audit/results/pht_round5
    python3 -m oracle.audit.round5 addendum    # rewrite coverage, strata, predictions
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "oracle/audit/inputs"
OUT = ROOT / "oracle/audit/results/pht_round5"
R3 = INPUTS / "hw_spectector_r3.jsonl"
R5 = INPUTS / "hw_spectector_r5.jsonl"
PROGRAMS = ROOT / "oracle/translate/results/hw_rewrites_programs.jsonl"
GATE = ROOT / "oracle/translate/results/hw_rewrites_gate.jsonl"


def cells_by_sha() -> dict:
    out = collections.defaultdict(list)
    for ph in "abc":
        for c in map(json.loads, open(ROOT / "oracle/revizor/results/v1_topup" / ph / "plan.jsonl")):
            out[c["asm_sha256"]].append(c)
    return out


def inputs():
    with open(INPUTS / "spectector_round5.jsonl", "w") as f:
        for src in ("injected_spectector.jsonl", "hw_spectector_r5.jsonl"):
            f.write((INPUTS / src).read_text())
    # samples: round 4's, with the Revizor control programs' Spectector vote from round 5
    by_cell = {}
    r5 = {r["program_sha256"]: r for r in map(json.loads, open(R5))}
    for sha, cs in cells_by_sha().items():
        for c in cs:
            if sha in r5:
                by_cell[(c["group"].split("_")[-1], c["variant"])] = r5[sha]
    n_changed = 0
    with open(INPUTS / "pht_samples_round5.jsonl", "w") as f:
        for s in map(json.loads, open(INPUTS / "pht_samples_round4.jsonl")):
            if s["set"] == "revizor" and s["class"] == "SPECTRE_V1":
                _, _, grp, var = s["sample_id"].split("/")
                r = by_cell.get((grp, var))
                if r and r["verdict"] != "not_run":
                    if s["verdicts"].get("spectector") != r["verdict"]:
                        n_changed += 1
                    s["verdicts"]["spectector"] = r["verdict"]
                    s["reasons"]["spectector"] = r["reasons"]
            f.write(json.dumps(s) + "\n")
    print(f"spectector_round5.jsonl written; pht_samples_round5.jsonl: {n_changed} Revizor control vote(s) changed")


def _reduce(v):
    return "leak" if v in ("leak", "model_leak") else "safe" if v == "safe" else None


def addendum():
    from oracle.audit import stats as T
    prog = {r["sha"]: r for r in map(json.loads, open(PROGRAMS))}
    r3 = {}
    for r in map(json.loads, open(R3)):
        r3.setdefault(r["program_sha256"], r)
    r5rows = [json.loads(l) for l in open(R5)]
    r5 = {}
    for r in r5rows:
        r5.setdefault(r["program_sha256"], r)
    matrix = [json.loads(l) for l in open(OUT / "matrix.jsonl")]
    hw_keys = {r["key"]: r["program_sha256"] for r in r5rows}
    L = ["", "## hw-rewrites@1 (amendment 2026-12-18)", ""]
    gate = [json.loads(l) for l in open(GATE)]
    uni = [g for g in gate if g["check"] == "unicorn"]
    sp = [g for g in gate if g["check"] == "spectector" and g["mode"] == "rewritten"]
    L += [f"Gate: Unicorn {sum(g['pass'] for g in uni)} of {len(uni)} instruction forms equivalent; "
          f"Spectector probes {sum(g['match'] for g in sp)} of {len(sp)} as expected "
          "(`oracle/translate/results/hw_rewrites_gate.jsonl`).", ""]
    st = collections.Counter(p["status"] for p in prog.values())
    L += ["### Rewrite pass on the 664 programs", "", "| status | programs |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in st.most_common()]
    why = collections.Counter()
    for p in prog.values():
        if p["status"] == "rewrite_abstain":
            for a in p["abstain"]:
                if "x86 flags" in a:
                    why["x86 flags read later: " + a.split("x86 flags ")[1].split()[0]] += 1
                elif "Spectector flag state" in a:
                    why["Spectector flag state read later"] += 1
                else:
                    why[a[:60]] += 1
    L += ["", "Abstain reasons (sites; a program can have several):", "", "| reason | sites |", "|---|---|"]
    L += [f"| {k} | {v} |" for k, v in why.most_common()]
    ran = [s for s, r in r5.items() if r.get("round") == 5]
    vc = collections.Counter(r5[s]["verdict"] for s in ran)
    judged_new = [s for s in ran if r5[s]["verdict"] in ("model_leak", "safe")]
    judged_all = [s for s, r in r5.items() if r["verdict"] in ("model_leak", "safe")]
    sides = [r for r in r5rows if not r["key"].startswith("control:")]
    L += ["", "### Spectector on the rewritten programs", "",
          f"Run: {len(ran)} programs, twice each (one container per program). Verdicts: "
          + ", ".join(f"{k} {v}" for k, v in vc.most_common()) + ".",
          f"Programs judged (model leak or safe): {len(judged_all)} of 664 (round 3: "
          f"{sum(r['verdict'] in ('model_leak', 'safe') for r in r3.values())}); newly judged {len(judged_new)}.",
          f"Pair sides with a Spectector verdict: {sum(r['verdict'] in ('model_leak', 'safe') for r in sides)} "
          f"of {len(sides)}.", ""]
    ins = [r5[s]["rewrite"]["n_ins_after"] - r5[s]["rewrite"]["n_ins_before"] for s in ran]
    steps = [r5[s]["rewrite"]["window"]["steps_added"] for s in ran]
    mx = [r5[s]["rewrite"]["window"]["max_after"] for s in ran]
    if ran:
        import statistics as S
        L += ["Window inflation (rewritten programs): instructions added median "
              f"{S.median(ins)} (max {max(ins)}); muAsm steps added median {S.median(steps)} (max {max(steps)}); "
              f"longest muAsm path from a branch after the rewrite median {S.median(mx)}, max {max(mx)} "
              f"(window 200).", ""]
    # strata: agreement with Revizor on co-adjudicated pair sides, by rule
    def strat(pred):
        pr = []
        for m in matrix:
            k = m["key"]
            if k not in hw_keys:
                continue
            r = r5[hw_keys[k]]
            if not pred(r):
                continue
            pr.append((_reduce(m["verdicts"].get("spectector")), _reduce(m["verdicts"].get("revizor"))))
        co = [x for x in pr if None not in x]
        ag = T.agreement(pr)
        return ag, collections.Counter(co)
    rules = lambda r: (r.get("rewrite") or {}).get("rules", {})
    strata = [("all V1 hardware sides", lambda r: True),
              ("not rewritten (round 3 verdicts)", lambda r: r.get("round") != 5),
              ("rewritten (round 5)", lambda r: r.get("round") == 5),
              ("rewritten, with a dropped lock", lambda r: "A0.lock" in rules(r)),
              ("rewritten, no lock", lambda r: r.get("round") == 5 and "A0.lock" not in rules(r)),
              ("all, excluding lock-bearing rewritten", lambda r: "A0.lock" not in rules(r))]
    for rid in ("A1.bt", "A1.bsf", "A1.bswap", "A1.sets", "A1.sext.movs", "A1.sext.shift", "A1.jnp"):
        strata.append((f"rewritten with {rid}", lambda r, rid=rid: rid in rules(r)))
    L += ["### Spectector / Revizor agreement by stratum (pair sides, co-adjudicated)", "",
          "| stratum | n | raw (95% CI) | kappa (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |",
          "|---|---|---|---|---|---|---|---|"]
    f = lambda v, ci: f"{v:.3f} ({ci[0]:.3f}–{ci[1]:.3f})" if v == v else "–"
    for name, pred in strata:
        ag, co = strat(pred)
        L.append(f"| {name} | {ag['n']} | {f(ag['raw'], ag['raw_ci'])} | {f(ag['kappa'], ag['kappa_ci'])} | "
                 f"{co[('leak', 'leak')]} | {co[('leak', 'safe')]} | {co[('safe', 'leak')]} | {co[('safe', 'safe')]} |")
    with open(OUT / "report.md", "a") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"inputs": inputs, "addendum": addendum}[sys.argv[1]]()
