"""Drop-in fast replacement for pointer-lift's `_trace` (oracle/harness/pointer/lift.py).

pointer-lift@1 builds a fresh paged Unicorn machine (8 MB identity map plus page tables) for
EVERY trace, and a lift runs thousands of traces; nearly all the time went to the kernel
(one 88-group lift: 54 s user, 23,000 s system). This keeps one machine per process and, after
each run, restores what the run changed:
  - every byte range the run wrote (from its own write hooks), from a pristine image;
  - the regions _trace itself writes (code, halt, public fill, sz, window, stack slot);
  - registers, via a saved context;
  - Unicorn's translation cache for the code page (the code changes between bodies).
lift.py is frozen by hash in oracle/templates/pht/template.json, so it is not edited; callers
`install()` this, which swaps lift._trace. `selftest()` checks identical traces against the
original on given code and is run by `python3 -m oracle.harness.pointer.fast_trace`.
"""
from __future__ import annotations

from oracle.archleak import tainted as T
from oracle.harness.pointer import lift as PL

VERSION = "fast-trace@1"
_ORIG = PL._trace
_state: dict = {}


def _machine():
    if "uc" not in _state:
        uc = T._paged()
        _state["uc"] = uc
        _state["ctx"] = uc.context_save()
        _state["low"] = bytes(uc.mem_read(0, T.PHYS_LOW))
        _state["top"] = bytes(uc.mem_read(T.TOP_PHYS, 0x1000))
        _state["code"] = None
        _state["dirty"] = []
    return _state["uc"]


def _restore(uc):
    low, top = _state["low"], _state["top"]
    for a, n in _state["dirty"]:
        if a < T.PHYS_LOW:
            n = min(n, T.PHYS_LOW - a)
            uc.mem_write(a, low[a:a + n])
        elif T.TOP_PHYS <= a < T.TOP_PHYS + 0x1000:
            o = a - T.TOP_PHYS
            uc.mem_write(a, top[o:o + n])
    _state["dirty"] = []
    uc.context_restore(_state["ctx"])


def _w(uc, a, data):
    uc.mem_write(a, data)
    _state["dirty"].append((a, len(data)))


def fast_trace(code: bytes, x: int, window: bytes | None, sz: int, mode: str = "byte") -> tuple:
    uc = _machine()
    _restore(uc)
    if _state["code"] != code:
        if _state["code"] is not None:
            uc.mem_write(T.CODE, bytes(len(_state["code"])))
        uc.mem_write(T.CODE, code)
        uc.ctl_remove_cache(T.CODE, T.CODE + T.CODE_SIZE)
        _state["code"] = code
    _w(uc, T.HALT, b"\xf4")
    _w(uc, PL.PUBLIC_LO, PL.public_fill(mode))
    _w(uc, T.SZ, sz.to_bytes(8, "little"))
    if window is not None:
        _w(uc, T.SECRET, window)
    rsp = T.STACK - 0x100
    _w(uc, rsp, T.HALT.to_bytes(8, "little"))
    uc.reg_write(T.UC_X86_REG_RSP, rsp)
    uc.reg_write(T.UC_X86_REG_RDI, x)
    tr: list = []
    dirty = _state["dirty"]

    def on_write(u, k, a, s, v, _):
        tr.append(("w", a, s))
        dirty.append((T_phys(a), s))

    hs = [uc.hook_add(T.UC_HOOK_CODE, lambda u, a, s, _: tr.append(("pc", a))),
          uc.hook_add(T.UC_HOOK_MEM_READ, lambda u, k, a, s, v, _: tr.append(("r", a, s))),
          uc.hook_add(T.UC_HOOK_MEM_WRITE, on_write)]
    try:
        uc.emu_start(T.CODE, T.HALT, count=10_000)
    except T.UcError as e:
        tr.append(("fault", str(e)))
    finally:
        for h in hs:
            uc.hook_del(h)
    return tuple(tr)


def T_phys(a: int) -> int:
    """Virtual -> physical for the paged layout: low 8 MB identity, the top page -> TOP_PHYS."""
    a &= (1 << 64) - 1
    if a >= (1 << 64) - 0x1000:
        return T.TOP_PHYS + (a - ((1 << 64) - 0x1000))
    return a


def install():
    PL._trace = fast_trace
    return VERSION


def selftest(codes, xs=range(0, 17), modes=("byte", "word")) -> int:
    """Number of (code, x, mode, window) cases where fast and original traces differ."""
    bad = 0
    for code in codes:
        for mode in modes:
            for v in (PL.PROBE[mode][0], PL.PROBE[mode][1], 0, 7):
                for x in xs:
                    for sz in (T.A1_SIZE, PL.BIG_SZ):
                        a = _ORIG(code, x, PL.window(mode, v), sz, mode)
                        b = fast_trace(code, x, PL.window(mode, v), sz, mode)
                        bad += a != b
    return bad


if __name__ == "__main__":
    import json
    import sys
    import time
    from pathlib import Path
    ROOT = Path(__file__).resolve().parents[3]
    for p in (ROOT / "gen", ROOT / "spec", ROOT / "v54"):
        sys.path.insert(0, str(p))
    from gen.synth.spectector_gadgets import render_spec_gate_tainted
    from oracle.harness.pointer.lift_revizor import compile_template
    rows = [json.loads(l) for l in open(ROOT / "gen/gated_runs/pilot_gated.jsonl")]
    bodies = [r.get("gated_body") or r["body"] for r in rows if r["status"] in ("wrappable", "abstain")][:12]
    rv = [json.loads(l) for l in open(ROOT / "oracle/harness/pointer/results/lift_revizor_v1_88_masks.jsonl")]
    rbodies = [(r["body"], r["attacker_reg"]) for r in rv if r["status"] == "wrappable"][:4]
    codes = []
    for b in bodies:
        asm, _ = compile_template(render_spec_gate_tainted(b, attacker_reg="r15"))
        if asm:
            codes.append(T.assemble(asm)[0])
    for b, reg in rbodies:
        asm, _ = compile_template(render_spec_gate_tainted(b, attacker_reg=reg))
        codes.append(T.assemble(asm)[0])
    codes = [c for c in codes if c]
    t = time.time()
    n = selftest(codes)
    print(f"{len(codes)} programs; differing traces: {n} ({time.time() - t:.0f} s)")
    # whole-lift equality and speed
    t0 = time.time(); a = [PL.lift_code(c) for c in codes[-4:]]; t1 = time.time()
    install(); b = [PL.lift_code(c) for c in codes[-4:]]; t2 = time.time()
    print(f"lift_code equal: {a == b}; original {t1 - t0:.1f} s, fast {t2 - t1:.1f} s")
    sys.exit(1 if n or a != b else 0)
