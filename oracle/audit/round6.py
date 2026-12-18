"""PHT round 6 inputs and report addendum: Spectector with hw-rewrites@1 + hw-flags@1.

Prereg amendment 2026-12-18 (second). Round 6 = round 5's inputs with Spectector's vote
on the in-scope V1 hardware programs replaced by `hw_spectector_r6.jsonl`. Same voter as
rounds 3 to 5, not an extra one.

    python3 -m oracle.audit.round6 inputs      # spectector_round6.jsonl, pht_samples_round6.jsonl
    python3 -m oracle.audit.run --round 6 --phase b \\
        --spectector oracle/audit/inputs/spectector_round6.jsonl \\
        --harness oracle/audit/inputs/pointer_round4.jsonl \\
        --emulator oracle/audit/inputs/injected_broken.jsonl \\
        --samples oracle/audit/inputs/pht_samples_round6.jsonl \\
        --out oracle/audit/results/pht_round6
    python3 -m oracle.audit.round6 addendum    # coverage, strata, sensitivity, predictions
"""
from __future__ import annotations

import collections
import json
import re
import statistics as S
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INPUTS = ROOT / "oracle/audit/inputs"
OUT = ROOT / "oracle/audit/results/pht_round6"
R5 = INPUTS / "hw_spectector_r5.jsonl"
R6 = INPUTS / "hw_spectector_r6.jsonl"
R5_MATRIX = ROOT / "oracle/audit/results/pht_round5/matrix.jsonl"
PROGRAMS = ROOT / "oracle/translate/results/hw_flags_programs.jsonl"
GATE_U = ROOT / "oracle/translate/results/hw_flags_gate_unicorn.jsonl"
GATE_S = ROOT / "oracle/translate/results/hw_flags_gate_spectector.jsonl"


def cells_by_sha() -> dict:
    out = collections.defaultdict(list)
    for ph in "abc":
        for c in map(json.loads, open(ROOT / "oracle/revizor/results/v1_topup" / ph / "plan.jsonl")):
            out[c["asm_sha256"]].append(c)
    return out


def inputs():
    with open(INPUTS / "spectector_round6.jsonl", "w") as f:
        for src in ("injected_spectector.jsonl", "hw_spectector_r6.jsonl"):
            f.write((INPUTS / src).read_text())
    by_cell = {}
    r6 = {r["program_sha256"]: r for r in map(json.loads, open(R6))}
    for sha, cs in cells_by_sha().items():
        for c in cs:
            if sha in r6:
                by_cell[(c["group"].split("_")[-1], c["variant"])] = r6[sha]
    n_changed = 0
    with open(INPUTS / "pht_samples_round6.jsonl", "w") as f:
        for s in map(json.loads, open(INPUTS / "pht_samples_round5.jsonl")):
            if s["set"] == "revizor" and s["class"] == "SPECTRE_V1":
                _, _, grp, var = s["sample_id"].split("/")
                r = by_cell.get((grp, var))
                if r and r["verdict"] != "not_run":
                    if s["verdicts"].get("spectector") != r["verdict"]:
                        n_changed += 1
                    s["verdicts"]["spectector"] = r["verdict"]
                    s["reasons"]["spectector"] = r["reasons"]
            f.write(json.dumps(s) + "\n")
    print(f"spectector_round6.jsonl written; pht_samples_round6.jsonl: {n_changed} Revizor control vote(s) changed")


def _reduce(v):
    return "leak" if v in ("leak", "model_leak") else "safe" if v == "safe" else None


def fence_before_branch(att: str) -> bool:
    lines = [l.split("#")[0].strip() for l in att.splitlines()]
    lines = [l for l in lines if l and not l.endswith(":") and not l.startswith(".")]
    return any(a.startswith("lfence") and re.match(r"^j(?!mp)\w+\s", b) for a, b in zip(lines, lines[1:]))


def addendum():
    from oracle.audit import stats as T
    from oracle.audit.hw_spectector import find_programs, to_att
    prog = {r["sha"]: r for r in map(json.loads, open(PROGRAMS))}
    r5 = {}
    for r in map(json.loads, open(R5)):
        r5.setdefault(r["program_sha256"], r)
    r6rows = [json.loads(l) for l in open(R6)]
    r6 = {}
    for r in r6rows:
        r6.setdefault(r["program_sha256"], r)
    matrix = [json.loads(l) for l in open(OUT / "matrix.jsonl")]
    m5 = {m["key"]: m for m in map(json.loads, open(R5_MATRIX))}
    hw_keys = {r["key"]: r["program_sha256"] for r in r6rows}
    cells = cells_by_sha()
    variant = {sha: {c["variant"] for c in cs} for sha, cs in cells.items()}
    progs = find_programs(set(prog))
    att = {s: to_att(p)[0] or "" for s, p in progs.items()}

    L = ["", "## hw-rewrites@1 + hw-flags@1 (amendment 2026-12-18, second)", ""]
    u = [json.loads(l) for l in open(GATE_U)]
    sp = [json.loads(l) for l in open(GATE_S)]
    uni = [g for g in u if g["check"].startswith("unicorn")]
    mut = [g for g in u if g["check"] == "mutation"]
    rw = [g for g in sp if g["mode"] == "rewritten"]
    L += [f"Gate: Unicorn {sum(g['pass'] for g in uni)} of {len(uni)} forms equivalent; mutation caught on "
          f"{sum(not g['pass'] for g in mut)} of {len(mut)} mutated forms (every family); Spectector probes "
          f"{sum(g['match'] for g in rw if g['set'] == 'hw_flags')} of {sum(g['set'] == 'hw_flags' for g in rw)} "
          f"as expected, regression {sum(g['match'] for g in rw if g['set'] == 'flag_fault')} of "
          f"{sum(g['set'] == 'flag_fault' for g in rw)}.", ""]
    st = collections.Counter((p["scope"], p["status"]) for p in prog.values())
    L += ["### Pass on the in-scope programs", "", "| scope | status | programs |", "|---|---|---|"]
    L += [f"| {a} | {b} | {v} |" for (a, b), v in sorted(st.items())]
    ran = [s for s, r in r6.items() if r.get("round") == 6 and "rewrite" in r]
    vc = collections.Counter(r6[s]["verdict"] for s in ran)
    judged_all = [s for s, r in r6.items() if r["verdict"] in ("model_leak", "safe")]
    L += ["", "### Spectector on the rewritten programs", "",
          f"Run: {len(ran)} programs, twice each. Verdicts: " + ", ".join(f"{k} {v}" for k, v in vc.most_common()) + ".",
          f"Programs judged: {len(judged_all)} of 664 (round 5: "
          f"{sum(r['verdict'] in ('model_leak', 'safe') for r in r5.values())}).", ""]
    if ran:
        ins = [r6[s]["rewrite"]["n_ins_after"] - r6[s]["rewrite"]["n_ins_before"] for s in ran]
        mx = [r6[s]["rewrite"]["window"]["max_after"] for s in ran]
        L += [f"Window: instructions added median {S.median(ins)} (max {max(ins)}); longest muAsm path from a "
              f"branch after the rewrite median {S.median(mx)}, max {max(mx)} (window 200).", ""]
    # verdict transitions round 5 -> round 6 on programs that ran
    tr = collections.Counter((_reduce(r6[s].get("round5_verdict")) or r6[s].get("round5_verdict"),
                              _reduce(r6[s]["verdict"]) or r6[s]["verdict"]) for s in ran)
    L += ["### Verdict transitions, programs run in round 6 (round 5 -> round 6)", "", "| round 5 | round 6 | programs |",
          "|---|---|---|"] + [f"| {a} | {b} | {v} |" for (a, b), v in sorted(tr.items(), key=str)] + [""]

    def pairs(pred, sens=False):
        pr = []
        for m in matrix:
            k = m["key"]
            if k not in hw_keys:
                continue
            sha = hw_keys[k]
            r = r6[sha]
            if not pred(sha, r):
                continue
            sv = m["verdicts"].get("spectector")
            if sens and r.get("round6", {}).get("status") and r.get("round5_verdict"):
                sv = r["round5_verdict"]
            pr.append((_reduce(sv), _reduce(m["verdicts"].get("revizor"))))
        return pr

    rules = lambda r: (r.get("rewrite") or {}).get("rules", {})
    conds = lambda r: (r.get("rewrite") or {}).get("fix_conditions", {})
    is6 = lambda s, r: r.get("round") == 6 and "rewrite" in r
    strata = [("all V1 hardware sides", lambda s, r: True),
              ("run in round 6", is6),
              ("run in round 6, judged in round 5", lambda s, r: is6(s, r) and r.get("scope") == "judged_r5"),
              ("run in round 6, newly readable", lambda s, r: is6(s, r) and r.get("scope") == "flag_abstain_r5"),
              ("run in round 6, dropped lock", lambda s, r: is6(s, r) and "A0.lock" in rules(r)),
              ("run in round 6, no lock", lambda s, r: is6(s, r) and "A0.lock" not in rules(r)),
              ("run in round 6, longest path < 100", lambda s, r: is6(s, r) and r["rewrite"]["window"]["max_after"] < 100),
              ("run in round 6, longest path >= 100", lambda s, r: is6(s, r) and r["rewrite"]["window"]["max_after"] >= 100),
              ("run in round 6, a fixed jcc", lambda s, r: is6(s, r) and rules(r).get("F.reader.j")),
              ("run in round 6, no fixed jcc", lambda s, r: is6(s, r) and not rules(r).get("F.reader.j")),
              ("run in round 6, fixed carry (adc/sbb)", lambda s, r: is6(s, r) and "carry" in conds(r)),
              ("not in round 6 scope (round 5 rows)", lambda s, r: "round" not in r or r.get("round") != 6)]
    L += ["### Spectector / Revizor agreement by stratum (pair sides, co-adjudicated)", "",
          "| stratum | n | raw (95% CI) | kappa (95% CI) | leak/leak | leak/safe | safe/leak | safe/safe |",
          "|---|---|---|---|---|---|---|---|"]
    f = lambda v, ci: f"{v:.3f} ({ci[0]:.3f}–{ci[1]:.3f})" if v == v else "–"
    res = {}
    for name, pred in strata + [("sensitivity: unrepaired keep round 5 verdicts", lambda s, r: True)]:
        pr = pairs(pred, sens=name.startswith("sensitivity"))
        co = collections.Counter(x for x in pr if None not in x)
        ag = T.agreement(pr)
        res[name] = ag
        L.append(f"| {name} | {ag['n']} | {f(ag['raw'], ag['raw_ci'])} | {f(ag['kappa'], ag['kappa_ci'])} | "
                 f"{co[('leak', 'leak')]} | {co[('leak', 'safe')]} | {co[('safe', 'leak')]} | {co[('safe', 'safe')]} |")
    # predictions
    sides_ran = []
    for m in matrix:
        k = m["key"]
        if k in hw_keys and is6(hw_keys[k], r6[hw_keys[k]]) and k in m5:
            sides_ran.append((k, m, m5[k]))
    old_sl = [(k, m) for k, m, o in sides_ran
              if (_reduce(o["verdicts"].get("spectector")), _reduce(o["verdicts"].get("revizor"))) == ("safe", "leak")]
    flipped = [k for k, m in old_sl if _reduce(m["verdicts"].get("spectector")) == "leak"]
    old_ag = [(k, m) for k, m, o in sides_ran
              if _reduce(o["verdicts"].get("spectector")) and
              _reduce(o["verdicts"].get("spectector")) == _reduce(o["verdicts"].get("revizor"))]
    broke = [k for k, m in old_ag if _reduce(m["verdicts"].get("spectector")) and
             _reduce(m["verdicts"].get("spectector")) != _reduce(m["verdicts"].get("revizor"))]
    ls = []
    for m in matrix:
        k = m["key"]
        if k in hw_keys and is6(hw_keys[k], r6[hw_keys[k]]) and \
                (_reduce(m["verdicts"].get("spectector")), _reduce(m["verdicts"].get("revizor"))) == ("leak", "safe"):
            sha = hw_keys[k]
            cats = []
            if "A0.lock" in rules(r6[sha]):
                cats.append("dropped lock")
            if fence_before_branch(att.get(sha, "")):
                cats.append("fence before branch")
            if "shifted" in variant.get(sha, set()):
                cats.append("shifted")
            ls.append((k, sha, cats))
    judged_ran = sum(r6[s]["verdict"] in ("model_leak", "safe") for s in ran)
    flaky = sum(r6[s]["verdict"] == "flaky" for s in ran)
    a_all, a6 = res["all V1 hardware sides"], res["run in round 6"]
    ok = lambda b: "met" if b else "**missed**"
    L += ["", "### Predictions (amendment 2026-12-18, second, item 9)", "", "| prediction | result | |", "|---|---|---|",
          f"| judged ≥ 90% of programs run; none flaky | {judged_ran} of {len(ran)} judged, {flaky} flaky | "
          f"{ok(ran and judged_ran >= 0.9 * len(ran) and flaky == 0)} |",
          f"| raw agreement ≥ 85%, all sides | {a_all['raw']:.3f} (n {a_all['n']}) | {ok(a_all['raw'] >= 0.85)} |",
          f"| raw agreement ≥ 85%, round 6 stratum | {a6['raw']:.3f} (n {a6['n']}) | {ok(a6['raw'] >= 0.85)} |",
          f"| ≥ 75% of round 5 'Spectector safe, Revizor leak' sides (programs run) become agreements | "
          f"{len(flipped)} of {len(old_sl)} | {ok(old_sl and len(flipped) >= 0.75 * len(old_sl))} |",
          f"| < 10% of round 5 agreeing sides (programs run) become disagreements | {len(broke)} of {len(old_ag)} | "
          f"{ok(old_ag and len(broke) < 0.10 * len(old_ag))} |",
          f"| 'Spectector leak, Revizor safe' sides mostly carry lock / fence-before-branch / shifted | "
          f"{sum(bool(c) for _, _, c in ls)} of {len(ls)} | {ok(not ls or sum(bool(c) for _, _, c in ls) > len(ls) / 2)} |",
          ""]
    cc = collections.Counter(tuple(c) for _, _, c in ls)
    L += ["Leak/safe sides by static category (computed, not hand-read): " +
          ", ".join(f"{'+'.join(k) or 'none'} {v}" for k, v in cc.most_common()) + ".", ""]
    with open(OUT / "report.md", "a") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    {"inputs": inputs, "addendum": addendum}[sys.argv[1]]()
