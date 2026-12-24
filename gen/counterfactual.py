#!/usr/bin/env python3
"""One-edit counterfactuals of hardware-verified PHT template leaks (`counterfactual@1`).

A fenced twin differs from its leak by one `lfence`, and in pht_v1 that fence sits in the template's
gate, so the two BODIES are the same text. This makes contrasts whose two sides hold the same opcodes
and differ in one operand or one position inside the body:

  cut_transmit  transmit's address register -> a register that holds nothing secret       safe
  cut_access    access's address register   -> a register the attacker does not control    safe
  rewire_off    a register off the leak chain is changed the same way                       leak
  fence_pre     lfence just before the access                                               safe
  fence_mid     lfence just before the transmit                                             safe
  fence_post    lfence just after the transmit                                              leak
  mask_ok       attacker pointer masked into arr's 16 bytes, at the top of the body         safe
  mask_wide     same instruction, mask too wide to change the pointer                       leak
  mask_reg      same instruction and mask, wrong register                                   leak

The last column is a PREDICTION. It is never a label: labels come from the i5 run
(oracle/harness/pointer/score_counterfactual.py). Every variant keeps its parent's attack input,
training inputs and planted values, and must pass here first:
  leak side  every planted value reaches its own probe line and no other;
  safe side  the mispredicted run is the same for every planted value and touches no probe line;
  both       no training or attack input depends on the plant without speculation, faults or leaves
             mapped memory, and the harness's call sequence replays without a crash.
A variant that has no edit passing these is left out with its reason, never patched by hand.
The emulator has no speculation and so treats lfence as a no-op: fence_* are checked as leaks here
and the predicted side comes from the fence's position alone.

    python3 gen/counterfactual.py --run <bodies.jsonl of a template run>:<staged jsonl> [...] \
        --n 30 --out oracle/build/counterfactual_v1/pilot.jsonl
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from gen import chain as C  # noqa: E402
from oracle.archleak import tainted as T  # noqa: E402
from oracle.harness.pointer import lift as PL  # noqa: E402
from oracle.harness.pointer.replay_rounds import replay  # noqa: E402

VERSION = "counterfactual@1"
SEED = 20261223
PREDICTED = {"cut_transmit": "safe", "cut_access": "safe", "rewire_off": "leak",
             "fence_pre": "safe", "fence_mid": "safe", "fence_post": "leak",
             "mask_ok": "safe", "mask_wide": "leak", "mask_reg": "leak"}
# (leak side, safe side); every pair has the same multiset of opcodes and the same length
CONTRASTS = [("parent", "cut_transmit"), ("parent", "cut_access"),
             ("rewire_off", "cut_transmit"), ("rewire_off", "cut_access"),
             ("fence_post", "fence_pre"), ("fence_post", "fence_mid"),
             ("mask_wide", "mask_ok"), ("mask_reg", "mask_ok")]
# lfence in the template's gate, outside the body (amendment 2026-12-24): none of them is between the load of the
# bound and the transmit on the mispredicted path, so all are predicted to leak
GATE_FENCES = {"fence_load": "leak",     # just before the bound is first read
               "fence_entry": "leak",    # first instruction of the function
               "fence_else": "leak"}     # start of the side the attack input takes without misprediction
GATE_CONTRASTS = [(a, b) for a in GATE_FENCES for b in ("fence_pre", "fence_mid", "twin")]
MASK_OK = T.ARR | (T.A1_SIZE - 1)       # keeps arr+x for x < 16; sends arr+{16,272,1040} (PL.XS) to arr
MASK_WIDE = 0x3FFFFF                    # covers all of arr+x: changes nothing
POOL = ["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "r8", "r9", "r10", "r11", "r12", "r13", "r15"]
MAX_TRIES = 40


def opcodes(body: list[str]) -> collections.Counter:
    return collections.Counter(l.split()[0] for l in body if C.is_instr(l))


def _sub_reg(text: str, old: str, new: str) -> str:
    """Replace every spelling of register family `old` by `new` at the same width."""
    def width(r):
        if r == C.FAMILY[r]:
            return 0
        if re.fullmatch(r"e\w\w|r\d+d", r):
            return 1
        return 3 if r.endswith(("l", "h", "b")) else 2

    def rep(m):
        r = m.group(1)
        if C.FAMILY.get(r) != old:
            return m.group(0)
        same = [q for q, f in C.FAMILY.items() if f == new and width(q) == width(r) and not q.endswith("h")]
        return "%" + same[0]
    return re.sub(r"%(\w+)", rep, text)


def _edit_address(line: str, old: str, new: str) -> str:
    return re.sub(r"\([^()]*\)", lambda m: _sub_reg(m.group(0), old, new), line, count=1)


def used_registers(body: list[str]) -> list[str]:
    """Registers the body already names, so an edit brings in no new one."""
    seen = {C.FAMILY.get(r) for l in body for r in re.findall(r"%(\w+)", l)}
    return [r for r in POOL if r in seen]


def candidates(body: list[str], ch: dict, att: str, rng: random.Random) -> dict[str, list[tuple[list[str], dict]]]:
    """{kind: [(body, edit)]} in the order they are tried."""
    regs = used_registers(body)
    out: dict[str, list] = {k: [] for k in PREDICTED}

    def put(kind, i, line):
        if line != body[i]:
            out[kind].append((body[:i] + [line] + body[i + 1:], {"op": "replace", "line": i, "old": body[i], "new": line}))

    def insert(kind, i, line):
        out[kind].append((body[:i] + [line] + body[i:], {"op": "insert", "line": i, "new": line}))

    for kind, i in (("cut_transmit", ch["transmit"]), ("cut_access", ch["access"])):
        for new in rng.sample(regs, len(regs)):
            line = body[i]
            for old in ch["address_regs"][i]:
                line = _edit_address(line, old, new)
            put(kind, i, line)

    # the off-chain edit prefers a load's address register, the same place cut_* edits
    off = [i for i, l in enumerate(body) if C.is_instr(l) and i not in ch["lines"]]
    addr, other = [], []
    for i in off:
        s = body[i]
        inside = {C.FAMILY[r] for m in re.findall(r"\(([^()]*)\)", s) for r in re.findall(r"%(\w+)", m) if r in C.FAMILY}
        for old in sorted(inside - {"rbp", "rsp"}):
            addr += [(i, _edit_address(s, old, new)) for new in regs if new != old]
        if not inside:
            ops = C.split_operands(s.split(None, 1)[1]) if len(s.split(None, 1)) > 1 else []
            if len(ops) == 2 and ops[0].startswith("%") and ops[0][1:] in C.FAMILY:
                old = C.FAMILY[ops[0][1:]]
                other += [(i, s.replace(ops[0], _sub_reg(ops[0], old, new), 1)) for new in regs if new != old]
    for group in (addr, other):
        for i, line in rng.sample(group, len(group)):
            put("rewire_off", i, line)

    insert("fence_pre", ch["access"], "lfence")
    insert("fence_mid", ch["transmit"], "lfence")
    insert("fence_post", ch["transmit"] + 1, "lfence")
    insert("mask_ok", 0, f"andq\t${MASK_OK:#x}, %{att}")
    insert("mask_wide", 0, f"andq\t${MASK_WIDE:#x}, %{att}")
    for r in rng.sample([r for r in regs if r != att], len([r for r in regs if r != att])):
        insert("mask_reg", 0, f"andq\t${MASK_OK:#x}, %{r}")
    return {k: v[:MAX_TRIES] for k, v in out.items()}


def gate_fence(asm: str, kind: str) -> str:
    """The compiled template program with one lfence in its gate."""
    lines = asm.splitlines()
    at = {"fence_entry": lambda l: l.strip() == "gadget:", "fence_else": lambda l: l.strip() == ".Lgate_arch:",
          "fence_load": lambda l: re.match(r"\s*cmpq\s+sz\(%rip\), %rdi", l)}[kind]
    i = next(i for i, l in enumerate(lines) if at(l)) + (kind != "fence_load")
    return "\n".join(lines[:i] + ["\tlfence"] + lines[i:]) + "\n"


def check(code: bytes, lift: dict, leaks: bool) -> tuple[str, bool]:
    """('' if the program behaves as `leaks` says in the emulator, else why not; needs page 0)."""
    mode, x, lines = lift["mode"], lift["x"], {a["line_addr"] // PL.LINE for a in lift["alphabet"]}
    page0 = False
    for xi in [*lift["train_xs"], x]:
        a, b = (PL._trace(code, xi, PL.window(mode, v), T.A1_SIZE, mode) for v in PL.PROBE[mode])
        if a != b:
            return f"input {xi} depends on the plant without speculation", page0
        acc = PL._arch_accesses(a)
        if a[-1][0] == "fault" or not all(PL._exists(p) for p in acc):
            return f"input {xi} faults or leaves mapped memory without speculation", page0
        if {p // PL.LINE for p in acc} & lines:
            return f"input {xi} touches a probe line without speculation", page0
        page0 |= any(p < PL.PAGE0_END for p in acc)
    first = None
    for a in lift["alphabet"]:
        tr = PL._trace(code, x, PL.window(mode, a["value"]), PL.BIG_SZ, mode)
        hit = {p // PL.LINE for p in PL._arch_accesses(tr)} & lines
        if leaks and hit != {a["line_addr"] // PL.LINE}:
            return "a planted value does not reach exactly its own probe line", page0
        if not leaks:
            first = first or tr
            if tr != first:
                return "the mispredicted run still depends on the plant", page0
            if hit:
                return "the mispredicted run touches a probe line", page0
    return "", page0


def family(r: dict) -> dict:
    """All variants of one hardware-verified leak (row with gated_body, lift, id)."""
    body, lift, att = r["gated_body"], r["lift"], r.get("attacker_reg", "r15")
    out = {"version": VERSION, "id": r["id"], "attacker_reg": att, "lift": lift, "parent": body,
           "variants": {}, "left_out": {}}
    code = C.build_many([(body, att)])[0]
    if code is None:
        return {**out, "left_out": {"parent": "does not assemble"}}
    try:
        ch = C.analyse(body, lift, att, code)
    except C.ChainError as e:
        return {**out, "left_out": {"parent": str(e)}}
    out["chain"] = ch
    why, _ = check(code, lift, True)
    if why:
        return {**out, "left_out": {"parent": why}}
    vals = [a["value"] for a in lift["alphabet"]]
    rng = random.Random(f"{SEED}:{r['id']}")
    cands = candidates(body, ch, att, rng)
    flat = [(k, b, e) for k, v in cands.items() for b, e in v]
    codes = C.build_many([(b, att) for _, b, _ in flat])
    for (kind, b, edit), c in zip(flat, codes):
        if kind in out["variants"]:
            continue
        leaks = PREDICTED[kind] == "leak" or kind.startswith("fence_")
        if c is None:
            why = "does not assemble"
        else:
            why, page0 = check(c, lift, leaks)
            for mis in (True, False):
                if not why and not (res := replay(c, lift["mode"], lift["x"], lift["train_xs"], vals, rounds=10,
                                                  mistrain=mis))["ok"]:
                    why = f"call sequence: {res['why']}"
        if why:
            out["left_out"][kind] = why
            continue
        out["left_out"].pop(kind, None)
        out["variants"][kind] = {"body": b, "edit": edit, "predicted": PREDICTED[kind],
                                 "needs_page0": bool(lift["needs_page0"] or page0),
                                 "code_sha256": hashlib.sha256(c).hexdigest()}
    for kind in PREDICTED:
        if kind not in out["variants"]:
            out["left_out"].setdefault(kind, "no candidate edit")
    out["contrasts"] = [[a, b] for a, b in CONTRASTS if (a == "parent" or a in out["variants"]) and b in out["variants"]]
    return out


def verified_leaks(runs: list[str]) -> list[dict]:
    """Rows of the staged files whose hardware result is template_leak."""
    out = []
    for spec in runs:
        res, staged = spec.split(":")
        ok = {b["body"] for b in map(json.loads, open(res)) if b["result"] == "template_leak"}
        got = 0
        for r in map(json.loads, open(staged)):
            ident = f"{r['cond'].replace(':', '_')}_{r['wid']}"
            if ident in ok:
                got += 1
                out.append({"id": ident, "run": Path(res).parent.name, **r})
        if got != len(ok):
            raise SystemExit(f"{spec}: {len(ok)} template leaks but {got} staged rows match")
    return out


def main(argv=None):
    import concurrent.futures as cf
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run", nargs="+", required=True, help="scored bodies.jsonl:staged jsonl")
    ap.add_argument("--n", type=int, default=30, help="parents wanted, each with every variant (0 = all chains)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    rows = verified_leaks(a.run)
    by = collections.defaultdict(list)
    for r, c in zip(rows, C.of_rows(rows)):
        by[c["chain"]].append(r)
    none = len(by.pop(None, []))
    rng = random.Random(SEED)                      # one parent per chain, chains in seeded order
    parents = [rng.choice(sorted(by[k], key=lambda r: r["id"])) for k in rng.sample(sorted(by), len(by))]
    print(f"{len(rows)} verified leaks, {none} without a chain, {len(by)} distinct chains")
    with cf.ProcessPoolExecutor(a.workers) as ex:
        fams = list(ex.map(family, parents))
    full = [f for f in fams if len(f["variants"]) == len(PREDICTED)]
    keep = full[:a.n] if a.n else [f for f in fams if f["variants"]]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(f) + "\n" for f in keep))
    out.with_suffix(".all.jsonl").write_text("".join(json.dumps(f) + "\n" for f in fams))
    print(f"{len(full)} of {len(fams)} chains have all {len(PREDICTED)} variants; wrote {len(keep)} families, "
          f"{sum(len(f.get('contrasts', [])) for f in keep)} contrasts")
    lo = collections.Counter((k, re.sub(r"\d+", "N", w)) for f in fams for k, w in f["left_out"].items())
    for (k, w), n in lo.most_common():
        print(f"  left out {n:4d}  {k}: {w}")


if __name__ == "__main__":
    main()
