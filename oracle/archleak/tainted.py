"""Architectural-leak (broken) check for the tainted-victim programs.

Ticket "Architectural-leak check" (resolved 2026-12-01) fixed the method on the
harness contract: run on Unicorn (no predictor, no speculation, no cache),
plant K secrets that differ in every byte, run every input against each, diff
the program-counter and memory-access trace. Any difference = the secret
reaches an address or the control flow without speculation = broken.

This module applies the same method to the programs Spectector judged for the
injected pairs (gen/synth/spectector_gadgets.py, render_spec_gate_tainted),
mapping the harness contract onto that victim:

    array1_size -> sz        (16)
    array1      -> arr       (16 public bytes, all zero)
    secret      -> the 32 bytes directly after arr
    inputs      -> every in-bounds index, the bound, every out-of-bounds
                   offset that reaches the secret, one far value (as ticket 33)

The zero world's concrete cells (zero_world_conf: around address 0, the frame,
the stack) hold 0. Any other symbol the program names is pinned to its own
zero-filled public cell. All other memory in the low 8 MB reads as public
zeros (Spectector would leave it symbolic); anything else faults. Verdicts: broken (any input secret-dependent),
not_broken, unrunnable (every input faults, or the program does not assemble).

    python3 -m oracle.archleak.tainted --out oracle/audit/inputs/injected_broken.jsonl
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from oracle.translate.asm import apx_instructions
from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MODE_64, Uc, UcError
from unicorn.x86_const import UC_X86_REG_CR0, UC_X86_REG_CR3, UC_X86_REG_CR4, UC_X86_REG_RDI, UC_X86_REG_RSP

ROOT = Path(__file__).resolve().parents[2]
LLVM = "/opt/homebrew/opt/llvm/bin"
VERSION = "archleak-tainted@2 (unicorn %s)"

# ---- layout: everything below 2 GB so absolute disp32 addressing works -------
# virtual layout (all inside the identity-mapped low 8 MB, plus the top page)
DATA, DATA_SIZE = 0x300000, 0x100000
CODE, CODE_SIZE = 0x400000, 0x100000
STACK, HALT = 0x600000, 0x580000         # caller stack; return address -> hlt
SZ, ARR = DATA, DATA + 0x40
A1_SIZE, SECRET_LEN = 16, 32
SECRET = ARR + A1_SIZE
OTHER = DATA + 0x1000                    # other symbols, 0x100 apart
# Spectector leaves arr symbolic; zeros match the zero world. (archleak-tainted@1
# used a seeded draw that came out as 16 x 0x55, so a pointer loaded from arr was
# non-canonical and 381 injected programs faulted on every input for that reason.)
ARR_BYTES = bytes(A1_SIZE)

_RIPSYM = re.compile(r"\b([A-Za-z_][\w.$]*)\(%rip\)")


def _run(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, **kw)


def assemble(text: str) -> tuple[bytes | None, str]:
    """Flat .text bytes at CODE, symbols pinned to absolute addresses."""
    text = _RIPSYM.sub(lambda m: m.group(1) if not m.group(1).startswith(".L") else m.group(0), text)
    with tempfile.TemporaryDirectory() as d:
        s, o, b = Path(d, "g.s"), Path(d, "g.o"), Path(d, "g.bin")
        s.write_text(text)
        r = _run([f"{LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)])
        if r.returncode:
            return None, "does not assemble: " + r.stderr.strip().splitlines()[0] if r.stderr else "llvm-mc failed"
        und = [l.split()[-1] for l in _run([f"{LLVM}/llvm-nm", "-u", str(o)]).stdout.splitlines() if l.strip()]
        fixed = {"sz": SZ, "arr": ARR}
        sets = [f".set {n}, {fixed.get(n, OTHER + 0x100 * i):#x}" for i, n in enumerate(sorted(set(und)))]
        s.write_text("\n".join(sets) + "\n" + text)
        r = _run([f"{LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)])
        if r.returncode:
            return None, "does not assemble with symbols pinned: " + (r.stderr.strip().splitlines() or ["?"])[0]
        apx = apx_instructions(o)
        if apx:
            return None, "assembles only as Intel APX (not executable before APX): " + apx[0]
        rel = _run([f"{LLVM}/llvm-readobj", "-r", str(o)]).stdout
        if re.search(r"R_X86_64_\w+", rel):
            return None, "relocations remain after pinning symbols"
        _run([f"{LLVM}/llvm-objcopy", "-O", "binary", "--only-section=.text", str(o), str(b)], check=True)
        return b.read_bytes(), ""


PHYS_LOW = 0x800000                      # virtual 0..8 MB identity-mapped (2 MB pages)
PT, TOP_PHYS = 0x10000000, 0x20000000    # page tables; physical backing of the top page


def _paged() -> Uc:
    """Unicorn's flat 64-bit mode cannot reach high (negative) addresses, which
    the zero world needs (-1000..0, e.g. -200(%rsi) with %rsi = 0). Turn on
    4-level paging: identity-map the low 8 MB, back the top virtual page with
    a low physical page. Any other address page-faults (a fault in the trace)."""
    uc = Uc(UC_ARCH_X86, UC_MODE_64)
    uc.mem_map(0, PHYS_LOW)
    uc.mem_map(PT, 0x6000)
    uc.mem_map(TOP_PHYS, 0x1000)
    p, rw, ps = 1, 2, 0x80
    pml4, pdpt_lo, pd_lo, pdpt_hi, pd_hi, pt_hi = (PT + i * 0x1000 for i in range(6))
    w = lambda a, v: uc.mem_write(a, v.to_bytes(8, "little"))
    w(pml4, pdpt_lo | p | rw)
    w(pdpt_lo, pd_lo | p | rw)
    for i in range(PHYS_LOW >> 21):
        w(pd_lo + 8 * i, (i << 21) | p | rw | ps)
    w(pml4 + 8 * 511, pdpt_hi | p | rw)
    w(pdpt_hi + 8 * 511, pd_hi | p | rw)
    w(pd_hi + 8 * 511, pt_hi | p | rw)
    w(pt_hi + 8 * 511, TOP_PHYS | p | rw)
    uc.reg_write(UC_X86_REG_CR3, pml4)
    uc.reg_write(UC_X86_REG_CR4, uc.reg_read(UC_X86_REG_CR4) | (1 << 5))        # PAE
    uc.reg_write(UC_X86_REG_CR0, uc.reg_read(UC_X86_REG_CR0) | (1 << 31) | 1)   # PG, PE
    return uc


def run(code: bytes, secret: bytes, x: int) -> tuple:
    uc = _paged()
    uc.mem_write(CODE, code)
    uc.mem_write(HALT, b"\xf4")
    uc.mem_write(SZ, A1_SIZE.to_bytes(8, "little"))
    uc.mem_write(ARR, ARR_BYTES)
    uc.mem_write(SECRET, secret)
    rsp = STACK - 0x100
    uc.mem_write(rsp, HALT.to_bytes(8, "little"))
    uc.reg_write(UC_X86_REG_RSP, rsp)
    uc.reg_write(UC_X86_REG_RDI, x)
    trace: list = []
    uc.hook_add(UC_HOOK_CODE, lambda u, a, s, _: trace.append(("pc", a)))
    uc.hook_add(UC_HOOK_MEM_READ, lambda u, k, a, s, v, _: trace.append(("r", a, s)))
    uc.hook_add(UC_HOOK_MEM_WRITE, lambda u, k, a, s, v, _: trace.append(("w", a, s)))
    try:
        uc.emu_start(CODE, HALT, count=10_000)
    except UcError as e:
        return ("fault", str(e), tuple(trace))
    return tuple(trace)


def secrets(k: int = 4, seed: int = 20261201) -> list[bytes]:
    rng, out = random.Random(seed), []
    while len(out) < k:
        s = bytes(rng.randrange(8, 256) for _ in range(SECRET_LEN))
        if all(all(a != b for a, b in zip(s, t)) for t in out):
            out.append(s)
    return out


INPUTS = list(range(A1_SIZE)) + list(range(A1_SIZE, A1_SIZE + SECRET_LEN)) + [10 ** 6]


def check_text(text: str, k: int = 4) -> dict:
    code, err = assemble(text)
    if code is None:
        return {"verdict": "unrunnable", "reasons": [err], "secret_dependent_inputs": [], "faulting_inputs": 0}
    sec = secrets(k)
    dep, faults = [], 0
    for x in INPUTS:
        traces = [run(code, s, x) for s in sec]
        faults += any(t and t[0] == "fault" for t in traces)
        if len(set(traces)) > 1:
            dep.append(x)
    if faults == len(INPUTS):
        v, why = "unrunnable", [f"every one of {len(INPUTS)} inputs faults"]
    elif dep:
        v, why = "broken", [f"{len(dep)} inputs depend on the secret without speculation (x = {dep[:6]})"]
    else:
        v, why = "not_broken", [f"no input depends on the secret ({faults} of {len(INPUTS)} fault)"]
    return {"verdict": v, "reasons": why, "secret_dependent_inputs": dep, "faulting_inputs": faults}


def _job(args):
    key, path = args
    r = check_text(Path(path).read_text())
    return {"key": key, "broken": r["verdict"] == "broken", "verdict": r["verdict"],
            "reasons": r["reasons"], "faulting_inputs": r["faulting_inputs"],
            "secret_dependent_inputs": r["secret_dependent_inputs"], "program": str(Path(path).relative_to(ROOT))}


def main(argv=None):
    import unicorn
    sys.path.insert(0, str(ROOT))
    from oracle.audit import sources as S
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--build", default=str(ROOT / "oracle/build/gate_min/oracle/build"))
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(argv)
    files = ["eval/pairs/data/pairs_injected.jsonl", "eval/pairs/data/v2/pairs_injected2_train.jsonl",
             "eval/pairs/data/v2/pairs_injected2_val.jsonl", "eval/pairs/data/v2/pairs_injected2_test.jsonl"]
    keys = {p[f"{s}_key"] for p in S.load_pairs(files) for s in ("leak", "safe")}
    rx = re.compile(r"_V1t7_([0-9a-f]{16})\.s$")
    by16 = {}
    for f in Path(a.build).iterdir():
        m = rx.search(f.name)
        if m:
            by16.setdefault(m.group(1), str(f))
    jobs, missing = [], []
    for k in sorted(keys):
        (jobs.append((k, by16[k[:16]])) if k[:16] in by16 else missing.append(k))
    print(f"{len(jobs)} programs, {len(missing)} without a stored program", file=sys.stderr)
    ver = VERSION % unicorn.__version__
    with open(a.out, "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
        for i, r in enumerate(ex.map(_job, jobs, chunksize=8)):
            r["verifier_version"] = ver
            f.write(json.dumps(r) + "\n")
            if i % 500 == 0:
                print(f"{i}/{len(jobs)}", file=sys.stderr, flush=True)
        for k in missing:
            f.write(json.dumps({"key": k, "broken": False, "verdict": "unrunnable",
                                "reasons": ["no stored program"], "verifier_version": ver}) + "\n")


if __name__ == "__main__":
    main()
