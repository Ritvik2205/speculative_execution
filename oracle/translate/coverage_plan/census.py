"""Why Spectector does not judge the 664 V1 hardware programs (PHT round 3).

Read-only census, no verifier run. For each program of the V1 top-up
(oracle/audit/hw_spectector.py: plan cells -> program.asm by sha256 -> AT&T),
list every blocker:

  * static losses from the translation layer (oracle/translate/gas.py), and
  * parser rejections: every instruction line Spectector's own parser printed
    as `unsupported_ins(...)` in the round 3 run
    (oracle/build/translate/hw_v1_r3_r1_*/<sha16>.out). The parser lists every
    unsupported line of the text, not only the first executed one.

Programs that the translation layer refused before the run (static losses)
were never parsed, so their parser-level blockers are inferred from a
mnemonic table learnt on the 243 parsed programs: a (lock?, mnemonic stem)
seen only as unsupported is unsupported, seen only as parsed is supported,
anything else is reported as `unclassified:<stem>`.

Blockers are grouped into fix units (one rewrite each). Output:
  census.jsonl     one row per program: sha, verdict r3, blockers
  census.json      per-blocker counts, sole-blocker counts, greedy cumulative

    python3 -m oracle.translate.coverage_plan.census
"""
from __future__ import annotations

import collections
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from oracle.audit.hw_spectector import find_programs, plan_cells, to_att  # noqa: E402
from oracle.translate.gas import normalize, _instr_lines, _LABEL_PREFIX  # noqa: E402

HERE = Path(__file__).resolve().parent
R3 = ROOT / "oracle/audit/inputs/hw_spectector_r3.jsonl"
BUILD = ROOT / "oracle/build/translate"

_UNS = re.compile(r"^\s*\d+:\s*unsupported_ins\((.*)\)\s*$")
_SIZE = re.compile(r"(?<=.)[bwlq]$")


def norm_ins(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def stem(mn: str) -> str:
    """Mnemonic without the AT&T size suffix for the families we care about."""
    for fam in ("btc", "btr", "bts", "bt", "bsf", "bsr", "bswap", "xadd", "cmpxchg",
                "div", "idiv", "mul", "imul", "neg", "not", "rol", "ror", "rcl", "rcr",
                "shld", "shrd", "sar", "shl", "shr", "sal", "adc", "sbb", "xchg",
                "popcnt", "lzcnt", "tzcnt", "cbw", "cwd", "cdq", "cqo", "movsx", "movzx"):
        if re.fullmatch(fam + r"[bwlq]?", mn):
            return fam
    return mn


def key_of(ins: str) -> tuple[bool, str]:
    toks = ins.split()
    lock = bool(toks) and toks[0] in ("lock", "rep", "repe", "repne", "repz", "repnz")
    pre = toks[0] if lock else ""
    mn = toks[1] if lock and len(toks) > 1 else (toks[0] if toks else "")
    return (pre, stem(mn.lower()))


def fix_unit(pre: str, st: str, loss: str | None = None) -> list[str]:
    """Map one rejected instruction (or static loss) to the fix units it needs."""
    if loss is not None:
        m = re.search(r"does not model '([^']+)'", loss)
        if not m:
            return ["other-static:" + loss[:60]]
        mn = m.group(1)
        if group_of(mn):
            return [group_of(mn)]
        if mn.startswith("register "):
            return ["high-byte/r8w-r15w register"]
        if mn.startswith("memory-indirect"):
            return ["memory-indirect branch"]
        cc = re.sub(r"^(cmov|set|j)", "", mn)
        cc = re.sub(r"[wlq]$", "", cc) if mn.startswith("cmov") else cc
        fam = re.match(r"^(cmov|set|j)", mn)
        fam = fam.group(1) if fam else mn
        if cc in ("o", "no"):
            return [f"cc overflow ({fam}o/{fam}no)"]
        if cc in ("p", "np", "po", "pe"):
            return [f"cc parity ({fam}p/{fam}np)"]
        if cc in ("s", "ns"):
            return [f"cc sign ({fam}s/{fam}ns)"]
        return ["unmodelled:" + mn]
    units = []
    if pre == "lock":
        units.append("lock prefix")
    elif pre:
        units.append(f"{pre} prefix")
    g = group_of(st)
    if g:
        units.append(g)
    elif not pre and st not in SUPPORTED_STEMS and not _SOURCE_SUPPORTED.match(st):
        units.append("unclassified:" + st)
    return units


# Fix units for instruction bodies Spectector rejects (parser listings of round 3,
# and for idiv/cwtl the muasm_translator table read in
# docs/research/2026-11-18-verifier-internals.md, branch research/verifier-internals).
_GROUPS = [
    (re.compile(r"^bt[crs]?$"), "bt/bts/btr/btc"),
    (re.compile(r"^bs[fr]$"), "bsf/bsr"),
    (re.compile(r"^bswap[lq]?$"), "bswap"),
    (re.compile(r"^i?div$"), "div/idiv"),
    (re.compile(r"^(cwtd|cltd|cqto|cwtl|cltq|cbtw)$"), "cwtd/cwtl (acc sign-extend)"),
    (re.compile(r"^loop(n?[ez])?$|^loopn?e$"), "loop/loopne"),
    (re.compile(r"^j[er]?cxz$"), "jrcxz"),
]
# Bodies never parsed in round 3 but accepted by the translator's suffix stripping
# (decw -> dec, movzbq -> movz; same rule that accepts decb / movzbl in parsed programs).
_SOURCE_SUPPORTED = re.compile(r"^(dec|inc|movz|movs)[bwlq]{0,2}$")


def group_of(st: str) -> str | None:
    for rx, name in _GROUPS:
        if rx.match(st):
            return name
    return None


SUPPORTED_STEMS: set[str] = set()

# Rewrite tiers (plan.md section 2), applied cumulatively.
SCENARIOS = [
    ("A0 lock dropped (bytes equal modulo F0)", ["lock prefix"]),
    ("A1 exact straight-line rewrites", ["bt/bts/btr/btc", "bsf/bsr", "bswap", "cc sign (sets/setns)",
                                         "cwtd/cwtl (acc sign-extend)", "cc parity (jp/jnp)"]),
    ("A2 division (needs muAsm div/rem check)", ["div/idiv"]),
    ("B  flag-model approximations (o/no, p/np in cmov/set, jo/jno)",
     ["cc overflow (cmovo/cmovno)", "cc parity (cmovp/cmovnp)", "cc overflow (seto/setno)",
      "cc parity (setp/setnp)", "cc overflow (jo/jno)"]),
    ("C  control-flow rewrites (loop/loopne, jrcxz)", ["loop/loopne", "jrcxz"]),
]


def main():
    cells = plan_cells()
    shas = sorted({c["asm_sha256"] for c in cells})
    cache = HERE / ".cache_texts.json"     # not committed: llvm-mc pass takes ~25 min
    progs = {} if cache.exists() else find_programs(set(shas))
    r3 = {}
    for l in open(R3):
        r = json.loads(l)
        r3.setdefault(r["program_sha256"], r)

    # parser listings from round 3 run 1
    outs = {}
    for p in glob.glob(str(BUILD / "hw_v1_r3_r1_*" / "*.out")):
        outs[Path(p).stem] = Path(p)

    if cache.exists():
        c = json.loads(cache.read_text())
        texts, static = c["texts"], c["static"]
        shas_todo = []
    else:
        texts, static = {}, {}
        shas_todo = shas
    for sha in shas_todo:
        if sha not in progs:
            static[sha] = ["program not found locally"]
            continue
        att, err = to_att(progs[sha])
        if att is None:
            static[sha] = [err]
            continue
        n = normalize(att)
        texts[sha] = n.text
        static[sha] = list(n.losses) + ([] if n.fidelity == "identical"
                                        else [f"fidelity {n.fidelity}"])

    if not cache.exists():
        cache.write_text(json.dumps({"texts": texts, "static": static}))

    def ins_list(text):
        lines = text.splitlines()
        return [norm_ins(_LABEL_PREFIX.sub(r"\2", lines[i])) for i in _instr_lines(lines)]

    # learn supported / unsupported (prefix, stem) from parsed programs
    seen_ok, seen_bad = collections.Counter(), collections.Counter()
    parsed_uns = {}
    for sha, text in texts.items():
        o = outs.get(sha[:16])
        if o is None:
            continue
        uns = set()
        for line in o.read_text(errors="replace").splitlines():
            m = _UNS.match(line)
            if m:
                uns.add(norm_ins(m.group(1)))
        parsed_uns[sha] = uns
        for ins in ins_list(text):
            (seen_bad if ins in uns else seen_ok)[key_of(ins)] += 1
    bad_keys = {k for k in seen_bad if k not in seen_ok}
    mixed = {k for k in seen_bad if k in seen_ok}
    SUPPORTED_STEMS.update(st for (pre, st) in seen_ok if not pre)

    rows = []
    for sha in shas:
        units, detail = set(), collections.Counter()
        for loss in static[sha]:
            for u in fix_unit("", "", loss):
                units.add(u)
        if sha in texts:
            if sha in parsed_uns:
                source = "parser"
                for ins in parsed_uns[sha]:
                    pre, st = key_of(ins)
                    for u in fix_unit(pre, st):
                        units.add(u)
                    detail[(pre + " " + st).strip()] += 1
            else:
                source = "inferred"
                for ins in ins_list(texts[sha]):
                    k = key_of(ins)
                    if k in seen_ok and not group_of(k[1]):
                        continue
                    if k[1].startswith(("cmov", "set")) or (k[1].startswith("j") and not group_of(k[1])):
                        continue   # condition codes: covered by the static losses
                    us = fix_unit(*k)
                    if us:
                        units.update(us)
                        detail[(k[0] + " " + k[1]).strip()] += 1
        else:
            source = "none"
        v = r3.get(sha, {})
        rows.append({"sha": sha, "r3_verdict": v.get("verdict"), "r3_reasons": v.get("reasons"),
                     "parse_source": source, "blockers": sorted(units),
                     "rejected_instructions": dict(detail)})

    blocked = [r for r in rows if r["blockers"]]
    unblocked = [r for r in rows if not r["blockers"]]
    per = collections.Counter(u for r in rows for u in r["blockers"])
    sole = collections.Counter(r["blockers"][0] for r in rows if len(r["blockers"]) == 1)
    # greedy: at each step fix the unit that makes the most remaining programs blocker-free
    remaining = [set(r["blockers"]) for r in blocked]
    fixed, cum, total = set(), [], len(unblocked)
    while True:
        best, gain = None, 0
        cand = {u for s in remaining for u in s} - fixed
        for u in cand:
            g = sum(1 for s in remaining if s and s <= fixed | {u})
            if g > gain or (g == gain and best is not None and per[u] > per[best]):
                best, gain = u, g
        if best is None or gain == 0:
            # fall back: fix the most frequent remaining unit (unlocks in combination)
            left = collections.Counter(u for s in remaining if not s <= fixed for u in s - fixed)
            if not left:
                break
            best = left.most_common(1)[0][0]
        fixed.add(best)
        now = sum(1 for s in remaining if s <= fixed)
        cum.append({"fix": best, "programs_blocker_free": total + now,
                    "of": len(rows)})
        if all(s <= fixed for s in remaining):
            break

    # pair sides covered (1,582 rows of hw_spectector_r3.jsonl), per scenario
    sides = [json.loads(l)["program_sha256"] for l in open(R3) if not json.loads(l)["key"].startswith("control:")]
    blk = {r["sha"]: set(r["blockers"]) for r in rows}
    scen = {}
    acc = set()
    for name, units in SCENARIOS:
        acc |= set(units)
        ok = {sha for sha, b in blk.items() if b <= acc}
        scen[name] = {"fixed": sorted(acc), "programs": len(ok),
                      "pair_sides": sum(1 for x in sides if x in ok), "pair_sides_total": len(sides)}

    summary = {
        "scenarios_cumulative": scen,
        "programs": len(rows),
        "r3_verdicts": dict(collections.Counter(r["r3_verdict"] for r in rows)),
        "parse_source": dict(collections.Counter(r["parse_source"] for r in rows)),
        "blocker_free_now": len(unblocked),
        "blocker_free_now_r3_verdicts": dict(collections.Counter(r["r3_verdict"] for r in unblocked)),
        "programs_per_blocker": dict(per.most_common()),
        "sole_blocker": dict(sole.most_common()),
        "n_blockers_per_program": dict(sorted(collections.Counter(len(r["blockers"]) for r in rows).items())),
        "greedy_cumulative": cum,
        "learnt_unsupported_keys": sorted(" ".join(k).strip() for k in bad_keys),
        "mixed_keys": sorted(" ".join(k).strip() for k in mixed),
    }
    with open(HERE / "census.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    (HERE / "census.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
