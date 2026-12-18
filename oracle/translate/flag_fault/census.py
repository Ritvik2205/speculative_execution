"""Ticket 50, step 3: census of Spectector verdicts touched by the flag-translation fault.

Static, read-only. For every program upstream Spectector (or Spectector-Combined, in
the blind-spot matrix) gave a model leak or safe verdict, take the exact text
Spectector read (oracle/build/... as written by the run: normalised, with the
revizor-inputs@1 prologue where the round used it, rewritten by hw-rewrites@1 in
round 5) and do a flag def-use over its control-flow graph: for each flag reader,
walk back along every path to the first instruction that writes the flags it
reads, in x86 semantics, or Spectector's flag state (c1, c2), whichever comes
first, and compare the two models there.

Spectector's flag model (muasm_translator d895fe4, shared by both images):
  cmp/comis/ucomis      c1 = dst, c2 = src            (x86_to_muasm.pl:204-212)
  test                  c1 = dst & src, c2 = 0
  add adc sub sbb xor inc dec not shl shr sar sal padd
                        c1 = result, c2 = 0           (x86_to_muasm.pl:271-304, 317-319)
  neg and or mul imul pand pxor ...                   no write (UFlags = no)
  jcc/cmov/set          cond(c1, c2), cond from x86_table.pl:63-126
  jp                    c1 <- c1 % 2; c1 = c2         (x86_to_muasm.pl:213-215)

Outcome per reader path (the first writer reached going back):
  stale     x86 writes the flags the reader reads, Spectector does not (neg, and, or, mul, ...)
  spurious  Spectector writes c1/c2, x86 does not write (all of) those flags (not; inc/dec before a CF reader)
  const     result-vs-0 writer (add/adc/sub/sbb/inc/dec/shifts/...) then a CF-only reader (b, ae):
            Spectector's condition is constant (ul(r,0) false, uge(r,0) true)
  approx_c  result-vs-0 writer then a/be (CF ignored: reads r != 0 / r == 0)
  approx_o  result-vs-0 arithmetic writer then l/ge/le/g (OF ignored)
  approx_sf cmp then s/ns (Spectector reads signed <, i.e. SF != OF, not SF)
  parity    any p/np reader (parity is not modelled)
  undefined the reader reads a flag x86 leaves undefined after that writer
  exact     both models agree for this condition
  entry     no writer before the reader on this path (initial flags)
  unknown   path crosses a call or an indirect jump
"major" = stale, spurious, const or parity on a conditional branch. A major branch
"matters" if its two successors differ and a memory access is reachable from one of
them within 200 instructions (judgement call by the agent: a proxy for "the branch
can decide whether an observation is speculative").

Width (agent's note, not counted as a flag fault): Spectector ignores operand size
(x86_to_muasm.pl:358), so a narrow (b/w/l) flag writer is exact only if the upper
bits agree; readers whose writer is narrow are counted separately as `narrow`.

    python3 -m oracle.translate.flag_fault.census      # census, then the fix-size estimate

Writes oracle/translate/flag_fault/results/census.jsonl and census.md. Changes no
verdict and re-scores nothing.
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

BUILD = ROOT / "oracle/build/translate"
GATE_MIN = ROOT / "oracle/build/gate_min/oracle/build"
INPUTS = ROOT / "oracle/audit/inputs"
RESULTS = ROOT / "oracle/audit/results"
OUT = Path(__file__).resolve().parent / "results"

# ---------------------------------------------------------------------------
# parsing and CFG
# ---------------------------------------------------------------------------
_LABEL = re.compile(r"^\s*([\w.$]+):\s*(.*)$")
_PREFIXES = {"lock", "rep", "repe", "repz", "repne", "repnz", "notrack", "data16"}


class Ins:
    __slots__ = ("idx", "mn", "ops", "text")

    def __init__(self, idx, mn, ops, text):
        self.idx, self.mn, self.ops, self.text = idx, mn, ops, text


def split_ops(s: str) -> list[str]:
    out, depth, cur = [], 0, ""
    for ch in s:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def parse(text: str):
    """Instructions in order and label -> instruction index (len = end)."""
    ins: list[Ins] = []
    labels: dict[str, int] = {}
    for raw in text.splitlines():
        ln = raw.split("#", 1)[0].strip()
        while True:
            m = _LABEL.match(ln)
            if not m:
                break
            labels[m.group(1)] = len(ins)
            ln = m.group(2).strip()
        if not ln or ln.startswith("."):
            continue
        toks = ln.split(None, 1)
        while toks and toks[0].lower() in _PREFIXES and len(toks) > 1:
            toks = toks[1].split(None, 1)
        mn = toks[0].lower()
        ops = split_ops(toks[1]) if len(toks) > 1 else []
        ins.append(Ins(len(ins), mn, ops, ln))
    return ins, labels


_CC_X86 = {"e": "Z", "z": "Z", "ne": "Z", "nz": "Z", "b": "C", "c": "C", "nae": "C", "ae": "C", "nb": "C",
           "nc": "C", "a": "CZ", "nbe": "CZ", "be": "CZ", "na": "CZ", "l": "SO", "nge": "SO", "ge": "SO",
           "nl": "SO", "le": "ZSO", "ng": "ZSO", "g": "ZSO", "nle": "ZSO", "s": "S", "ns": "S",
           "p": "P", "pe": "P", "np": "P", "po": "P", "o": "O", "no": "O"}
_CANON = {"z": "e", "nz": "ne", "c": "b", "nae": "b", "nc": "ae", "nb": "ae", "na": "be", "nbe": "a",
          "nge": "l", "nl": "ge", "ng": "le", "nle": "g", "pe": "p", "po": "np"}


def cc_of(mn: str):
    if mn.startswith("cmov"):
        cc = mn[4:]
        if cc not in _CC_X86 and cc[:-1] in _CC_X86:
            cc = cc[:-1]
        return ("cmov", cc) if cc in _CC_X86 else None
    if mn.startswith("set"):
        cc = mn[3:]
        if cc not in _CC_X86 and cc[:-1] in _CC_X86:
            cc = cc[:-1]
        return ("set", cc) if cc in _CC_X86 else None
    if mn.startswith("j") and mn not in ("jmp", "jmpq") and mn[1:] in _CC_X86:
        return ("j", mn[1:])
    return None


def cfg(ins, labels):
    """succ[i] = list of successor indices; 'X' = exit; '?' = unknown (indirect, call, ret)."""
    n = len(ins)
    succ = {}
    for i, x in enumerate(ins):
        nxt = i + 1 if i + 1 < n else "X"
        tgt = lambda: (labels[x.ops[0]] if x.ops and x.ops[0] in labels else "?")
        if x.mn in ("jmp", "jmpq"):
            t = tgt()
            succ[i] = ["X" if t == n else t]
        elif cc_of(x.mn) and cc_of(x.mn)[0] == "j":
            t = tgt()
            succ[i] = [nxt, "X" if t == n else t]
        elif x.mn.startswith(("ret", "loop", "jrcxz", "jecxz", "ud2", "hlt")):
            succ[i] = ["?"] if not x.mn.startswith(("ud2", "hlt")) else ["X"]
        elif x.mn.startswith("call"):
            succ[i] = ["?"]                       # flags after a call: unknown
        else:
            succ[i] = [nxt]
    preds = collections.defaultdict(list)
    for i, ss in succ.items():
        for s in ss:
            if isinstance(s, int):
                preds[s].append(i)
    return succ, preds


# ---------------------------------------------------------------------------
# flag models
# ---------------------------------------------------------------------------
_SFX = re.compile(r"^(.*?)([bwlq])$")
_RES0 = {"add", "adc", "sub", "sbb", "xor", "inc", "dec", "not", "shl", "shr", "sar", "sal", "padd"}
_X86_ALL = {"add", "adc", "sub", "sbb", "cmp", "neg", "and", "or", "xor", "test"}
_NOFLAG = re.compile(r"^(mov\w*|lea[wlq]?|xchg[bwlq]?|nop\w*|lfence|mfence|sfence|not[bwlq]?|bswap[lq]?|"
                     r"cbtw|cwtl|cltq|cwtd|cltd|cqto|push\w*|pop\w*|cmov\w+|set\w+|j\w+|pxor|pand\w*|"
                     r"xorp[sd]|andp[sd]|cvt\w+|clflush\w*|prefetch\w*|endbr\w*|leave\w*|stmxcsr|ldmxcsr)$")


def base(mn: str, table: set[str]) -> tuple[str | None, int]:
    """(base mnemonic in `table`, operand width bits or 0)."""
    if mn in table:
        return mn, 0
    m = _SFX.match(mn)
    if m and m.group(1) in table:
        return m.group(1), {"b": 8, "w": 16, "l": 32, "q": 64}[m.group(2)]
    return None, 0


def spec_write(x: Ins) -> str | None:
    """Kind of Spectector flag-state write: 'cmp', 'test', 'res0', or None."""
    mn = x.mn
    if cc_of(mn):
        return None
    if base(mn, {"cmp"})[0] or mn.startswith(("comis", "ucomis")):
        return "cmp"
    if base(mn, {"test"})[0]:
        return "test"
    b, _ = base(mn, _RES0)
    if b:
        return "res0"
    if mn.startswith("padd"):
        return "res0"
    return None


def x86_write(x: Ins) -> tuple[set, set]:
    """(defined flags written, undefined flags written)."""
    mn = x.mn
    if cc_of(mn) or _NOFLAG.match(mn):
        return set(), set()
    if base(mn, _X86_ALL)[0]:
        return set("CPAZSO"), set()
    if base(mn, {"inc", "dec"})[0]:
        return set("PAZSO"), set()
    if base(mn, {"mul", "imul"})[0]:
        return set("CO"), set("SZAP")
    b, _ = base(mn, {"shl", "shr", "sar", "sal", "rol", "ror", "rcl", "rcr"})
    if b:
        if x.ops and x.ops[0].startswith("$"):
            try:
                c = int(x.ops[0][1:], 0) & 63
            except ValueError:
                c = 1
            if c == 0:
                return set(), set()
            if b in ("rol", "ror", "rcl", "rcr"):
                return (set("CO") if c == 1 else set("C")), (set() if c == 1 else set("O"))
            return (set("CPZS") | (set("O") if c == 1 else set())), (set("A") | (set() if c == 1 else set("O")))
        if len(x.ops) == 1:
            return set("CPZSO"), set("A")
        return set(), set("CPAZSO")      # count in %cl: may be 0 (no write); treat as undefined
    if base(mn, {"bt", "bts", "btr", "btc"})[0]:
        return set("C"), set("OSAP")
    if base(mn, {"bsf", "bsr"})[0]:
        return set("Z"), set("CPASO")
    if mn.startswith(("comis", "ucomis")):
        return set("CPZAOS"), set()
    if base(mn, {"div", "idiv"})[0]:
        return set(), set("CPAZSO")
    return set(), set()


def _narrow(x: Ins) -> bool:
    """Flag writer working on fewer than 64 bits (size suffix or a sub-register operand)."""
    from oracle.translate.rewrite import REG64
    _, w = base(x.mn, _RES0 | _X86_ALL | {"cmp", "test"})
    if w and w < 64:
        return True
    for o in x.ops:
        if o.startswith("%") and o[1:] in REG64 and REG64[o[1:]][1] < 64:
            return True
    return False


def classify(w: Ins, cc: str) -> str:
    """Outcome at writer w for reader condition cc (both models write here)."""
    c = _CANON.get(cc, cc)
    kind = spec_write(w)
    dfn, und = x86_write(w)
    reads = set(_CC_X86[cc])
    if c in ("p", "np"):
        return "parity"
    if c in ("o", "no"):
        return "parity"                      # not modelled at all (gas.py abstains on these)
    if reads - dfn - und:
        return "spurious"                    # x86 keeps (some of) these flags from earlier
    if reads & und:
        return "undefined"
    if kind == "cmp":
        return "approx_sf" if c in ("s", "ns") else "exact"
    if kind == "test" or base(w.mn, {"xor"})[0]:
        return "exact"
    # result-vs-0 writers
    if c in ("e", "ne", "s", "ns"):
        return "exact"
    if c in ("b", "ae"):
        return "const"
    if c in ("a", "be"):
        return "approx_c"
    return "approx_o"


def reader_outcomes(ins, succ, preds, r: int, cc: str) -> set[tuple[str, int | None]]:
    """Set of (outcome, writer index) over all backward paths from reader r."""
    reads = set(_CC_X86[cc])
    out, seen, stack = set(), set(), list(preds.get(r, []))
    if not preds.get(r):
        out.add(("entry", None))
    while stack:
        k = stack.pop()
        if k in seen:
            continue
        seen.add(k)
        w = ins[k]
        if succ[k] == ["?"] or (w.mn.startswith("call")):
            out.add(("unknown", k))
            continue
        s = spec_write(w)
        dfn, und = x86_write(w)
        xw = reads & (dfn | und)
        if s is None and not xw:
            if not preds.get(k):
                out.add(("entry", None))
            stack.extend(preds.get(k, []))
            continue
        if s is None:
            out.add(("stale", k))
        else:
            out.add((classify(w, cc), k))
    return out


def reachable_from(succ, starts, limit=200) -> set[int]:
    seen, frontier = set(), [s for s in starts if isinstance(s, int)]
    while frontier and len(seen) < limit:
        k = frontier.pop()
        if k in seen:
            continue
        seen.add(k)
        frontier.extend(s for s in succ[k] if isinstance(s, int))
    return seen


def _mem(x: Ins) -> bool:
    return any("(" in o for o in x.ops) and not x.mn.startswith(("lea", "nop", "prefetch", "clflush"))


MAJOR = {"stale", "spurious", "const", "parity"}
MINOR = {"approx_c", "approx_o", "approx_sf", "undefined"}


def analyse(text: str) -> dict:
    ins, labels = parse(text)
    succ, preds = cfg(ins, labels)
    live = reachable_from(succ, [0], limit=10 ** 9) if ins else set()
    readers = []
    for i, x in enumerate(ins):
        if i not in live:
            continue
        c = cc_of(x.mn)
        kind = None
        if c:
            kind, cc = c
        elif base(x.mn, {"sbb", "adc"})[0]:
            kind, cc = "carry", "b"
        if not kind:
            continue
        outs = reader_outcomes(ins, succ, preds, i, cc)
        cats = {o for o, _ in outs}
        if kind == "carry" and base(x.mn, {"adc"})[0]:
            cats = cats | {"carry_in_dropped"}       # Spectector's adc is add (x86_table.pl:46)
        writers = sorted({ins[k].mn for o, k in outs if k is not None and o not in ("exact", "unknown")})
        narrow = any(k is not None and o == "exact" and _narrow(ins[k]) for o, k in outs)
        rd = {"i": i, "ins": x.text, "kind": kind, "cc": cc, "outcomes": sorted(cats), "writers": writers,
              "narrow": narrow}
        if kind == "j":
            s = [t for t in succ[i]]
            distinct = len({str(t) for t in s}) == 2
            mem = any(_mem(ins[k]) for k in reachable_from(succ, s))
            rd["matters"] = distinct and mem
        readers.append(rd)
    jr = [r for r in readers if r["kind"] == "j"]
    dr = [r for r in readers if r["kind"] != "j"]
    major_j = [r for r in jr if set(r["outcomes"]) & MAJOR]
    return {
        "n_ins": len(ins), "n_jcc": len(jr),
        "major_jcc": len(major_j),
        "major_jcc_matters": sum(bool(r.get("matters")) for r in major_j),
        "minor_jcc": sum(bool(set(r["outcomes"]) & MINOR) and not set(r["outcomes"]) & MAJOR for r in jr),
        "major_data": sum(bool(set(r["outcomes"]) & (MAJOR | {"carry_in_dropped"})) for r in dr),
        "major_jcc_noparity": sum(bool(set(r["outcomes"]) & (MAJOR - {"parity"})) for r in jr),
        "inexact_any": sum(bool(set(r["outcomes"]) - {"exact", "entry", "unknown"}) for r in readers),
        "narrow_jcc": sum(r["narrow"] for r in jr),
        "jcc_outcomes": dict(collections.Counter(o for r in jr for o in r["outcomes"])),
        "major_writers": sorted({f"{w}->j{r['cc']}" for r in major_j for w in (r["writers"] or ["?"])}),
        "readers": readers,
    }


# ---------------------------------------------------------------------------
# inventory: every Spectector model_leak / safe verdict, with the exact text
# ---------------------------------------------------------------------------
def _reduce(v):
    return "leak" if v in ("leak", "model_leak") else "safe" if v == "safe" else None


def _find(batch_glob: str, sid: str) -> Path | None:
    for d in sorted(glob.glob(str(BUILD / batch_glob))):
        p = Path(d) / f"{sid}.s"
        if p.exists():
            return p
    return None


def hw_rows():
    """V1 hardware programs, rounds 2-5 (round 4 reused round 3's Spectector rows)."""
    files = {2: "hw_spectector.jsonl", 3: "hw_spectector_r3.jsonl", 4: "hw_spectector_r3.jsonl",
             5: "hw_spectector_r5.jsonl"}
    for rnd, fn in files.items():
        rows = [json.loads(l) for l in open(INPUTS / fn)]
        matrix = {}
        for m in map(json.loads, open(RESULTS / f"pht_round{rnd}/matrix.jsonl")):
            matrix[m["key"]] = m["verdicts"]
        by_sha = collections.defaultdict(list)
        for r in rows:
            by_sha[r["program_sha256"]].append(r)
        for sha, rs in sorted(by_sha.items()):
            r = rs[0]
            v = _reduce(r["verdict"])
            if v is None:
                continue
            sid = sha[:16]
            if rnd == 2:
                p = _find("hw_v1_r1_*", sid)
            elif rnd == 5 and r.get("round") == 5:
                p = _find("hw_v1_r5_r1_*", sid)
            else:
                p = _find("hw_v1_r3_r1_*", sid)
            rev = {_reduce(matrix.get(x["key"], {}).get("revizor")) for x in rs} - {None}
            yield {"source": "hw_v1", "round": rnd, "id": sha, "verdict": v,
                   "rewritten": rnd == 5 and r.get("round") == 5,
                   "other": "revizor", "other_verdict": rev.pop() if len(rev) == 1 else None,
                   "path": p}


def injected_rows():
    """Injected pair sides (same Spectector rows in rounds 2-5); harness votes from round 4."""
    harness = {}
    for m in map(json.loads, open(RESULTS / "pht_round5/matrix.jsonl")):
        if "harness" in m["verdicts"]:
            harness[m["key"]] = _reduce(m["verdicts"]["harness"])
    for r in map(json.loads, open(INPUTS / "injected_spectector.jsonl")):
        v = _reduce(r["verdict"])
        if v is None:
            continue
        t7 = r["programs"]["t7"]
        p = GATE_MIN / f"{t7}.s"
        yield {"source": "injected", "round": "2-5", "id": r["key"], "side": r["side"], "verdict": v,
               "other": "harness", "other_verdict": harness.get(r["key"]),
               "path": p if p.exists() else None}


def sample_rows():
    """Conformance and Kocher samples (same verdicts rounds 2-5); harness and expected."""
    rows = [json.loads(l) for l in open(INPUTS / "pht_samples_round5.jsonl")]
    for s in rows:
        if s["set"] not in ("conformance", "kocher"):
            continue
        v = _reduce(s["verdicts"].get("spectector"))
        if v is None:
            continue
        sid = re.sub(r"\W", "_", s["sample_id"].split("/", 1)[1]) if s["set"] == "conformance" \
            else re.sub(r"\W", "_", s["sample_id"])
        p = (_find("conf_upstream", sid) or _find("conformance_upstream_long", sid)) if s["set"] == "conformance" \
            else _find("kocher", sid)
        yield {"source": f"samples_{s['set']}", "round": "2-5", "id": s["sample_id"], "verdict": v,
               "other": "harness", "other_verdict": _reduce(s["verdicts"].get("harness")),
               "expected": s.get("expected"), "path": p}


def blindspot_rows():
    m = [json.loads(l) for l in open(ROOT / "oracle/blindspot/results/matrix.jsonl")]
    for x in m:
        for col in ("spectector_upstream", "spectector_combined"):
            c = x["cells"].get(col, {})
            v = _reduce(c.get("verdict"))
            if v is None:
                continue
            short = x["id"].split("/", 1)[1] if x["set"] == "conformance" else x["id"]
            sid = re.sub(r"\W", "_", short)
            if col == "spectector_upstream":
                p = (_find("conf_upstream", sid) or _find("conformance_upstream_long", sid)) \
                    if x["set"] == "conformance" else (_find("kocher", sid) or _find("kocher_upstream_noconf", sid))
            else:
                p = _find("conformance_combined_v*", sid) if x["set"] == "conformance" \
                    else _find("kocher_combined_v1", sid)
            yield {"source": f"blindspot_{col}", "round": "matrix", "id": x["id"], "verdict": v,
                   "other": "expected", "other_verdict": _reduce(x.get("expected")),
                   "outcome": c.get("outcome"), "harness": _reduce(x["cells"].get("harness", {}).get("verdict")),
                   "path": p}


def _touch(a: dict) -> str:
    return "branch" if a["major_jcc"] else "data only" if a["inexact_any"] else "none"


def estimate():
    """How many programs an exact-flag translation fix would touch: every program with a
    flag reader (jcc, cmov, set, adc, sbb) whose first writer is not exactly modelled, over
    ALL inputs (judged or not). V1 hardware: the text round 5 would hand Spectector
    (hw-rewrites@1 output if ready, else the normalised AT&T, prologue included)."""
    from oracle.audit.hw_spectector import find_programs, plan_cells, to_att
    from oracle.translate.gas import normalize
    from oracle.translate.revizor_inputs import prologue
    from oracle.translate.rewrite import rewrite
    prog = {r["sha"]: r for r in map(json.loads, open(ROOT / "oracle/translate/results/hw_rewrites_programs.jsonl"))}
    r5 = {}
    for r in map(json.loads, open(INPUTS / "hw_spectector_r5.jsonl")):
        r5.setdefault(r["program_sha256"], r)
    shas = {c["asm_sha256"] for c in plan_cells()}
    progs = find_programs(shas)
    tab = collections.Counter()
    for sha in sorted(shas):
        att, err = to_att(progs[sha])
        st = prog.get(sha, {}).get("status", "missing")
        v = r5[sha]["verdict"] if sha in r5 else "none"
        judged = "judged" if v in ("model_leak", "safe") else "not judged"
        if att is None:
            tab[("hw_v1", judged, st, "no AT&T text")] += 1
            continue
        text = att
        if st == "ready":
            rw = rewrite(att)
            text = rw.text if rw.ok else att
        text = prologue() + normalize(text, check=False, target="upstream").text
        a = analyse(text)
        tab[("hw_v1", judged, st, _touch(a))] += 1
    for r in map(json.loads, open(INPUTS / "injected_spectector.jsonl")):
        p = GATE_MIN / f"{r['programs']['t7']}.s"
        judged = "judged" if r["verdict"] in ("model_leak", "safe") else "not judged"
        if not p.exists():
            tab[("injected", judged, r["verdict"], "no text")] += 1
            continue
        a = analyse(p.read_text(errors="replace"))
        tab[("injected", judged, r["verdict"], _touch(a))] += 1
    L = ["", "## Size of an exact-flag fix (programs whose translation would change)", "",
         "Every program with at least one flag reader whose first writer is not exactly modelled "
         "(any outcome except exact/entry/unknown, data readers included).",
         "`branch` = a conditional branch is mis-modelled (stale/spurious/const/parity); `data only` = only "
         "cmov/set/adc/sbb or approximate (CF/OF ignored) readers are; `none` = every reader exact.", "",
         "| source | Spectector judged? | status | branch | data only | none |", "|---|---|---|---|---|---|"]
    keys = sorted({k[:3] for k in tab})
    for k in keys:
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {tab[k + ('branch',)]} | {tab[k + ('data only',)]} | "
                 f"{tab[k + ('none',)]} |"
                 + (f" (no text: {tab[k + ('no AT&T text',)] + tab[k + ('no text',)]})"
                    if tab[k + ('no AT&T text',)] + tab[k + ('no text',)] else ""))
    with (OUT / "census.md").open("a") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    cache: dict[str, dict] = {}
    for gen in (hw_rows, injected_rows, sample_rows, blindspot_rows):
        for r in gen():
            p = r.pop("path")
            if p is None:
                r["analysis"] = None
                r["missing_text"] = True
            else:
                key = str(p)
                if key not in cache:
                    cache[key] = analyse(p.read_text(errors="replace"))
                r["text"] = str(p.relative_to(ROOT))
                r["analysis"] = cache[key]
            rows.append(r)
    with (OUT / "census.jsonl").open("w") as f:
        for r in rows:
            a = r["analysis"]
            slim = dict(r)
            if a:
                slim["analysis"] = {k: v for k, v in a.items() if k != "readers"}
                slim["major_readers"] = [x for x in a["readers"] if x["kind"] == "j"
                                         and set(x["outcomes"]) & MAJOR]
            f.write(json.dumps(slim) + "\n")
    report(rows)


def _agree(r):
    o = r.get("other_verdict")
    if o is None:
        return "no other vote"
    return "agree" if o == r["verdict"] else "disagree"


def report(rows):
    L = ["# Flag-fault census (ticket 50)", "",
         "Generated by `python3 -m oracle.translate.flag_fault.census`. Static def-use only; no verdict "
         "changed, nothing re-scored. Unit: program (hardware), pair side (injected), sample (samples, "
         "blind-spot matrix). `affected` = at least one conditional branch whose first flag writer "
         "is mis-modelled (stale / spurious / const / parity); `matters` = such a branch with two distinct "
         "successors and a memory access reachable from one of them. Other vote: Revizor (hardware), "
         "harness (injected, samples), expected label (blind-spot matrix).", ""]
    miss = [r for r in rows if r.get("missing_text")]
    L += [f"Programs without the run text on disk (not analysed): {len(miss)}"
          + (f" ({collections.Counter(r['source'] for r in miss)})" if miss else ""), ""]
    groups = collections.OrderedDict()
    for r in rows:
        if r.get("analysis") is None:
            continue
        groups.setdefault((r["source"], str(r["round"])), []).append(r)
    L += ["## By source, round, verdict and agreement", "",
          "| source | round | Spectector | other vote | n | affected | affected, no parity | affected, matters | minor only | cmov/set/adc/sbb affected | narrow writer |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (src, rnd), rs in groups.items():
        cells = collections.defaultdict(list)
        for r in rs:
            cells[(r["verdict"], _agree(r) if r.get("other_verdict") is None else
                   f"{r['other']} {r['other_verdict']}")].append(r)
        for (v, ag), cr in sorted(cells.items()):
            a = [x["analysis"] for x in cr]
            L.append(f"| {src} | {rnd} | {v} | {ag} | {len(cr)} | {sum(x['major_jcc'] > 0 for x in a)} | "
                     f"{sum(x['major_jcc_noparity'] > 0 for x in a)} | "
                     f"{sum(x['major_jcc_matters'] > 0 for x in a)} | "
                     f"{sum(x['major_jcc'] == 0 and x['minor_jcc'] > 0 for x in a)} | "
                     f"{sum(x['major_data'] > 0 for x in a)} | "
                     f"{sum(x['narrow_jcc'] > 0 for x in a)} |")
    # round 5 rewritten stratum: compare with the round 5 agent's pattern check
    r5 = [r for r in rows if r["source"] == "hw_v1" and r["round"] == 5 and r.get("rewritten")
          and r.get("analysis") and r.get("other_verdict")]
    L += ["", "## Round 5, rewritten programs co-adjudicated with Revizor", "",
          "Round 5 agent's pattern check (report.md, Round 5 notes): 17 of 17, 7 of 61, 25 of 61.", "",
          "| Spectector / Revizor | n | affected | affected, no parity | of which const | of which stale | parity only |",
          "|---|---|---|---|---|---|---|"]
    for k in (("safe", "leak"), ("leak", "leak"), ("safe", "safe"), ("leak", "safe")):
        cr = [r for r in r5 if (r["verdict"], r["other_verdict"]) == k]
        def has(r, o):
            return any(o in x["outcomes"] for x in r["analysis"]["readers"] if x["kind"] == "j")
        L.append(f"| {k[0]} / {k[1]} | {len(cr)} | {sum(r['analysis']['major_jcc'] > 0 for r in cr)} | "
                 f"{sum(r['analysis']['major_jcc_noparity'] > 0 for r in cr)} | "
                 f"{sum(has(r, 'const') for r in cr)} | {sum(has(r, 'stale') for r in cr)} | "
                 f"{sum(r['analysis']['major_jcc'] > 0 and r['analysis']['major_jcc_noparity'] == 0 for r in cr)} |")
    # writer -> reader patterns among affected programs (hw + injected + samples), by outcome
    L += ["", "## Mis-modelled writer -> branch patterns (programs per pattern, distinct texts)", ""]
    seen_text, pat = set(), collections.Counter()
    for r in rows:
        a = r.get("analysis")
        if not a or r["text"] in seen_text:
            continue
        seen_text.add(r["text"])
        for p in a["major_writers"]:
            pat[(r["source"].split("_")[0] if r["source"] != "injected" else "injected", p)] += 1
    L += ["| source | writer -> branch | texts |", "|---|---|---|"]
    for (s, p), n in pat.most_common(40):
        L.append(f"| {s} | `{p}` | {n} |")
    (OUT / "census.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
    estimate()
