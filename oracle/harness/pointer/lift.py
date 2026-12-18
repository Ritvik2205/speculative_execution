"""Planted-pointer front end, lift (Mac, Unicorn): where does each program transmit?

Prereg amendment 2026-12-13 (second), item 3. For one tainted-victim program
(gen/synth/spectector_gadgets.render_spec_gate_tainted) find, without any
hardware:

  attack input x   an out-of-bounds index whose mispredicted in-bounds path
                   reads the plant window and then touches an address that is
                   a function of the planted value (the transmit);
  mode             word (every aligned 8-byte word of the window = the value)
                   or byte (every byte = the value);
  transmit kind    load or store;
  alphabet         planted values whose transmit lines are distinct, far apart,
                   touched by nothing else, inside memory the i5 can map.

The mispredicted path is run architecturally by raising `sz`, so the in-bounds
side executes on the out-of-bounds x. World and symbol layout are those of
oracle/archleak/tainted.py (data 0x300000, arr 0x300040, code 0x400000).

    python3 -m oracle.harness.pointer.lift --out oracle/harness/pointer/lift.jsonl
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import re
import sys
from pathlib import Path

from oracle.archleak import tainted as T

VERSION = "pointer-lift@1"
WINDOW_END = T.ARR + 2048               # plant window: [SECRET, ARR + 2 KB)
XS = (16, 272, 1040)                    # first x whose path reads the window wins
LINE, PAGE = 64, 4096
HW_LOW, HW_HIGH = 0, 0x800000           # what the i5 run maps (page 0 only with mmap_min_addr=0)
PAGE0_END = 0x10000                     # below this needs vm.mmap_min_addr = 0
PTR_TARGETS = (0x620000, 0x7F0000)      # free world memory for word-mode targets
MAX_K, MIN_K = 64, 4
SEED = 20261213
BIG_SZ = 1 << 40
PUBLIC_LO = T.ARR - 512                 # amendment 2026-12-13 (third): word-mode public fill
PUBLIC_PTR = 0x610800


def public_fill(mode: str) -> bytes:
    """[PUBLIC_LO, SECRET): word mode = PUBLIC_PTR in every aligned word, byte mode = zeros.
    The caller writes sz afterwards (it sits inside this range)."""
    n = T.SECRET - PUBLIC_LO
    if mode != "word":
        return bytes(n)
    return PUBLIC_PTR.to_bytes(8, "little") * (n // 8)


def _trace(code: bytes, x: int, window: bytes | None, sz: int, mode: str = "byte") -> tuple:
    """archleak's run() with the public fill, a planted window and a chosen sz."""
    uc = T._paged()
    uc.mem_write(T.CODE, code)
    uc.mem_write(T.HALT, b"\xf4")
    uc.mem_write(PUBLIC_LO, public_fill(mode))
    uc.mem_write(T.SZ, sz.to_bytes(8, "little"))
    if window is not None:
        uc.mem_write(T.SECRET, window)
    rsp = T.STACK - 0x100
    uc.mem_write(rsp, T.HALT.to_bytes(8, "little"))
    uc.reg_write(T.UC_X86_REG_RSP, rsp)
    uc.reg_write(T.UC_X86_REG_RDI, x)
    tr: list = []
    uc.hook_add(T.UC_HOOK_CODE, lambda u, a, s, _: tr.append(("pc", a)))
    uc.hook_add(T.UC_HOOK_MEM_READ, lambda u, k, a, s, v, _: tr.append(("r", a, s)))
    uc.hook_add(T.UC_HOOK_MEM_WRITE, lambda u, k, a, s, v, _: tr.append(("w", a, s)))
    try:
        uc.emu_start(T.CODE, T.HALT, count=10_000)
    except T.UcError as e:
        tr.append(("fault", str(e)))
    return tuple(tr)


def window(mode: str, v: int) -> bytes:
    n = WINDOW_END - T.SECRET
    if mode == "byte":
        return bytes([v & 0xFF]) * n
    word = (v & (2**64 - 1)).to_bytes(8, "little")
    lead = (T.SECRET - T.ARR) % 8           # keep words aligned to arr (64-aligned)
    buf = (word * (n // 8 + 2))[lead:lead + n] if lead else (word * (n // 8 + 1))[:n]
    return buf


def _mem(tr):
    return [(i, e) for i, e in enumerate(tr) if e[0] in ("r", "w")]


def first_dependence(t1: tuple, t2: tuple):
    """Index into t1 of the first memory access whose address differs, if it comes before
    any program-counter divergence. Returns (index, kind) or (None, why)."""
    for i, (a, b) in enumerate(zip(t1, t2)):
        if a == b:
            continue
        if a[0] == "pc" or b[0] == "pc":
            return None, "control flow diverges first"
        if a[0] in ("r", "w") and a[0] == b[0] and a[1] != b[1]:
            return i, "load" if a[0] == "r" else "store"
        return None, "traces differ in kind"
    return None, "no access depends on the plant"


def _addr_at(tr: tuple, i: int):
    e = tr[i] if i < len(tr) else None
    return e[1] if e and e[0] in ("r", "w") else None


def _exists(a: int) -> bool:
    return HW_LOW <= a < HW_HIGH


def _arch_accesses(tr):
    return [e[1] for e in tr if e[0] in ("r", "w")]


PROBE = {"word": (0x6A0000, 0x7A4000), "byte": (0x5C, 0xE8)}


def find_transmit(code: bytes, xs=XS):
    """First (x, mode, transmit index, kind) over xs in order, word before byte; else None.
    The committed lift uses xs = XS; prereg amendment 2026-12-17 (second), item 5, re-runs
    it with a wider xs (oracle/harness/pointer/lift_sensitivity.py)."""
    for x in xs:
        for mode in ("word", "byte"):
            v1, v2 = PROBE[mode]
            t1 = _trace(code, x, window(mode, v1), BIG_SZ, mode)
            t2 = _trace(code, x, window(mode, v2), BIG_SZ, mode)
            i, kind = first_dependence(t1, t2)
            if i is not None:
                return x, mode, i, kind
    return None


def lift_code(code: bytes, xs=XS) -> dict:
    out = {"lift_version": VERSION}
    # --- find attack input and transmit
    probe = PROBE
    found = find_transmit(code, xs)
    if not found:
        return {**out, "status": "abstain", "reason": "no cache transmit"}
    x, mode, ti, kind = found
    out.update(x=x, mode=mode, transmit_kind=kind, transmit_index=ti)

    # --- broken check under this plant (archleak rule): architectural runs must not depend on it
    arch_runs, broken, train = [], [], []
    for xi in list(range(T.A1_SIZE)) + [x]:
        ta = _trace(code, xi, window(mode, probe[mode][0]), T.A1_SIZE, mode)
        tb = _trace(code, xi, window(mode, probe[mode][1]), T.A1_SIZE, mode)
        bad = (ta and ta[-1][0] == "fault") or any(not _exists(a) for a in _arch_accesses(ta))
        if xi == x and bad:
            return {**out, "status": "abstain", "reason": "architectural run of the attack input faults "
                    "or reaches memory the i5 cannot map"}
        if bad:
            continue
        if ta != tb:
            broken.append(xi)       # still lifted: hardware test 1 must confirm it
        if xi != x:
            train.append(xi)
        arch_runs.append(ta)
    if not train:
        return {**out, "status": "abstain", "reason": "no in-bounds input runs on mappable memory"}
    high = [i for i, xi in enumerate(train) if all(a >= PAGE0_END for a in _arch_accesses(arch_runs[i]))]
    if high:   # prefer training that leaves page 0 alone, so the run needs no sysctl
        arch_runs = [arch_runs[i] for i in high] + arch_runs[len(train):]
        train = [train[i] for i in high]
    out["train_xs"] = train
    arch_addrs = [a for tr in arch_runs for a in _arch_accesses(tr)]
    if broken:   # the plant's own lines move with the value on the architectural path: count both
        for xi in broken:
            arch_addrs += _arch_accesses(_trace(code, xi, window(mode, probe[mode][1]), T.A1_SIZE, mode))

    # --- candidate values and their transmit lines
    if mode == "byte":
        cands = list(range(256))
    else:
        d = _addr_at(_trace(code, x, window(mode, 0x6A0000), BIG_SZ, mode), ti) - 0x6A0000
        lo, hi = PTR_TARGETS
        cands = [p - d for p in range(lo, hi, PAGE)] + list(range(0, 1 << 16, 64))
    noise, lines = set(), {}
    for a in arch_addrs:
        noise.add(a // LINE)
    for v in cands:
        tr = _trace(code, x, window(mode, v), BIG_SZ, mode)
        a = _addr_at(tr, ti)
        if a is None or not _exists(a):
            continue
        prefix_ok = all(_exists(e[1]) for e in tr[:ti] if e[0] in ("r", "w"))
        if not prefix_ok:
            continue
        for j, e in enumerate(tr):
            if e[0] in ("r", "w") and j != ti:
                noise.add(e[1] // LINE)
        lines.setdefault(a // LINE, v)       # first value per line
    window_lines = set(range(T.ARR // LINE, WINDOW_END // LINE + 1))
    free = sorted(l for l in lines if l not in noise and l not in window_lines)
    free_high = [l for l in free if l * LINE >= PAGE0_END]

    # --- spread: one line per page, pages not adjacent; else lines >= 2 apart
    rng = random.Random(SEED)

    def spread_of(cand):
        by_page: dict[int, int] = {}
        for l in cand:
            by_page.setdefault(l * LINE // PAGE, l)
        chosen, last = [], None
        for p in sorted(by_page):
            if last is None or p - last >= 2:
                chosen.append(by_page[p])
                last = p
        if len(chosen) >= MIN_K:
            return chosen, "page"
        chosen, last = [], None
        for l in cand:
            if last is None or l - last >= 2:
                chosen.append(l)
                last = l
        return chosen, "line"

    pick, spread = spread_of(free_high)
    if len(pick) < MIN_K:
        pick, spread = spread_of(free)
    if len(pick) > MAX_K:
        pick = sorted(rng.sample(pick, MAX_K))
    if len(pick) < MIN_K:
        return {**out, "status": "abstain", "reason": f"alphabet too small ({len(pick)} < {MIN_K})"}
    alphabet = [{"value": lines[l], "line_addr": l * LINE} for l in pick]
    needs_page0 = any(a < PAGE0_END for a in arch_addrs) or any(l * LINE < PAGE0_END for l in pick)
    return {**out, "status": "wrappable", "lift_broken": bool(broken), "broken_inputs": broken[:6],
            "spread": spread, "K": len(alphabet),
            "alphabet": alphabet, "needs_page0": needs_page0}


def lift_text(text: str, xs=XS) -> dict:
    code, err = T.assemble(text)
    if code is None:
        return {"lift_version": VERSION, "status": "abstain", "reason": err}
    return lift_code(code, xs)


def _job(args):
    key, path = args
    r = lift_text(Path(path).read_text())
    return {"key": key, "program": str(Path(path).relative_to(T.ROOT)), **r}


def main(argv=None):
    sys.path.insert(0, str(T.ROOT))
    from oracle.audit import sources as S
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--build", default=str(T.ROOT / "oracle/build/gate_min/oracle/build"))
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--files", nargs="*", help="lift these .s files instead (controls)")
    a = ap.parse_args(argv)
    if a.files:
        jobs = [(Path(f).stem, str(Path(f).resolve())) for f in a.files]
    else:
        files = ["eval/pairs/data/pairs_injected.jsonl", "eval/pairs/data/v2/pairs_injected2_train.jsonl",
                 "eval/pairs/data/v2/pairs_injected2_val.jsonl", "eval/pairs/data/v2/pairs_injected2_test.jsonl"]
        keys = {p[f"{s}_key"] for p in S.load_pairs(files) for s in ("leak", "safe")}
        rx = re.compile(r"_V1t7_([0-9a-f]{16})\.s$")
        by16 = {}
        for f in Path(a.build).iterdir():
            m = rx.search(f.name)
            if m:
                by16.setdefault(m.group(1), str(f))
        jobs = [(k, by16[k[:16]]) for k in sorted(keys) if k[:16] in by16]
        print(f"{len(jobs)} programs, {len(keys) - len(jobs)} without a stored program", file=sys.stderr)
    with open(a.out, "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
        for i, r in enumerate(ex.map(_job, jobs, chunksize=4)):
            f.write(json.dumps(r) + "\n")
            if i % 500 == 0:
                print(f"{i}/{len(jobs)}", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
