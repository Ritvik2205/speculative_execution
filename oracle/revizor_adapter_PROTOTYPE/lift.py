"""PROTOTYPE, throwaway. Ticket: .scratch/revizor-harness-adapter/issues/06-adapter-prototype.md

Lifts one Revizor hardware-label group into our user-space harness.

For the ORIGINAL program it finds the secret word (ticket "What is the secret in a fuzzed
program"): candidates are the input words that differ inside the counterexample class; each is
varied alone from the lowest-index class member k and emulated on Unicorn with every
architectural conditional branch flipped for <= 64 instructions or until the next conditional
branch. A word qualifies if it moves a wrong-path access and leaves the architectural trace
(every pc and every address) unchanged. Registers first, then the lowest sandbox offset.

For EVERY variant (original, fence_all, twin, ...) it then, with that same word:
  - writes build/<variant>.S : the program wrapped in our entry/exit (r14 = our sandbox,
    registers + flags from the input, 135 lfences, body, back to C);
  - writes build/<variant>.plan : measured input k, the word's byte offset in the input file,
    the static never-scored sets, and a plant table (value -> predicted L1D set) for every set
    the emulator can reach.

Unicorn has no speculation, so "flipped branch" emulation also predicts a set for fenced
variants; the hardware is what has to tell them apart.

    python3 oracle/revizor_adapter_PROTOTYPE/lift.py <group_dir> [<group_dir> ...]
"""
from __future__ import annotations

import json
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from capstone import CS_ARCH_X86, CS_MODE_64, Cs
from unicorn import (UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE,
                     UC_MODE_64, Uc, UcError)
from unicorn.x86_const import (UC_X86_REG_EFLAGS, UC_X86_REG_R14, UC_X86_REG_RAX, UC_X86_REG_RBP,
                               UC_X86_REG_RBX, UC_X86_REG_RCX, UC_X86_REG_RDI, UC_X86_REG_RDX,
                               UC_X86_REG_RIP, UC_X86_REG_RSI, UC_X86_REG_RSP)

LLVM = "/opt/homebrew/opt/llvm/bin"
HERE = Path(__file__).parent
BUILD = Path(os.environ.get("LIFT_BUILD", HERE / "build"))  # coverage: LIFT_BUILD=build_cov

# Unicorn layout mirrors Revizor's (docs/research/2026-12-02-revizor-sandbox-setup.md, section 1)
CODE = 0x100000
R14 = 0x400000                       # Main area; Faulty at +0x1000; GPR init at +0x2000
GPRS = [UC_X86_REG_RAX, UC_X86_REG_RBX, UC_X86_REG_RCX, UC_X86_REG_RDX, UC_X86_REG_RSI, UC_X86_REG_RDI]
REG_NAMES = ["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "flags"]
WINDOW = 64
VARY = 8                             # random values per candidate word in the qualification test
TABLE_PER_SET = 8
TABLE_TRIES = 20000
REACH_TRIES = 1500
FLAG_MASK = 0x8D7


# ---------------------------------------------------------------- program text --------------
def body_lines(asm: str) -> list[str]:
    """Revizor program.asm -> body lines (labels renamed local, macros and wrapper dropped)."""
    out = []
    for raw in asm.splitlines():
        line = raw.split("#")[0].strip()
        if not line or line.startswith((".intel_syntax", ".section", ".function_")):
            continue
        if line.startswith(".macro.") or line.startswith(".test_case_exit") or line == "jmp .test_case_exit":
            continue
        if line == ".bb_0.0:":
            continue
        line = re.sub(r"\.(bb_\d+\.\d+|exit_\d+)", lambda m: ".L" + m.group(1).replace(".", "_"), line)
        out.append(line)
    return out


def assemble_flat(lines: list[str]) -> bytes:
    src = ".intel_syntax noprefix\n" + "\n".join(lines) + "\n"
    with tempfile.TemporaryDirectory() as d:
        s, o, b = Path(d, "p.s"), Path(d, "p.o"), Path(d, "p.bin")
        s.write_text(src)
        subprocess.run([f"{LLVM}/llvm-mc", "-triple=x86_64-linux-gnu", "-filetype=obj", str(s), "-o", str(o)], check=True)
        subprocess.run([f"{LLVM}/llvm-objcopy", "-O", "binary", "--only-section=.text", str(o), str(b)], check=True)
        return b.read_bytes()


def jcc_targets(code: bytes) -> dict[int, tuple[int, int]]:
    """address of each conditional branch -> (taken target, fall-through)."""
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    out = {}
    for ins in md.disasm(code, CODE):
        # loop/loope/loopne are conditional branches too (rcx is decremented on both paths);
        # coverage ticket 07: 2 of 14 V1 groups branch only through loopne.
        if (ins.mnemonic.startswith("j") and ins.mnemonic != "jmp") or ins.mnemonic.startswith("loop"):
            out[ins.address] = (int(ins.op_str, 16), ins.address + ins.size)
    return out


# ---------------------------------------------------------------- emulation -----------------
def run(code: bytes, inp: bytes, flip: int | None = None):
    """Architectural run, or with the flip-th executed conditional branch flipped.

    Returns (arch_trace, wrong_path): arch_trace is a tuple of ('pc', off) / (kind, off, size) up to
    and including the flipped branch (whole run when flip is None); wrong_path is the list of
    (kind, off, size) in the flipped window ('r' covers read-modify-write too: read hook first),
    or None if the branch was never reached.
    """
    jcc = jcc_targets(code)
    end = CODE + len(code)
    uc = Uc(UC_ARCH_X86, UC_MODE_64)
    uc.mem_map(CODE, 0x10000)
    uc.mem_map(R14 - 0x1000, 0x4000)
    uc.mem_write(CODE, code + b"\xf4")
    uc.mem_write(R14, inp[:0x2000])
    uc.mem_write(R14 + 0x2000, inp[0x2000:0x2040])
    gpr = [int.from_bytes(inp[0x2000 + 8 * i:0x2008 + 8 * i], "little") for i in range(8)]
    for r, v in zip(GPRS, gpr):
        uc.reg_write(r, v)
    uc.reg_write(UC_X86_REG_EFLAGS, (gpr[6] & FLAG_MASK) | 2)
    uc.reg_write(UC_X86_REG_R14, R14)
    uc.reg_write(UC_X86_REG_RSP, R14 + 0xFF8)
    uc.reg_write(UC_X86_REG_RBP, R14 + 0xFF8)

    arch, wrong = [], []
    st = {"wp": False, "n": 0, "seen": 0, "stop_at": None}

    def on_code(u, addr, size, _):
        if st["wp"]:
            st["n"] += 1
            if st["n"] > WINDOW or addr in jcc or addr >= end:
                u.emu_stop()
            return
        if addr in jcc and flip is not None:
            if st["seen"] == flip:
                st["stop_at"] = addr
                u.emu_stop()          # stop BEFORE executing the branch
                return
            st["seen"] += 1
        arch.append(("pc", addr - CODE))

    def on_read(u, k, a, s, v, _):
        (wrong if st["wp"] else arch).append(("r", a - R14, s))

    def on_write(u, k, a, s, v, _):
        (wrong if st["wp"] else arch).append(("w", a - R14, s))

    uc.hook_add(UC_HOOK_CODE, on_code)
    uc.hook_add(UC_HOOK_MEM_READ, on_read)
    uc.hook_add(UC_HOOK_MEM_WRITE, on_write)
    try:
        uc.emu_start(CODE, end, count=10_000)
    except UcError as e:
        arch.append(("fault", str(e)))
        return tuple(arch), ([] if flip is None else None)
    if flip is None:
        return tuple(arch), []
    br = st["stop_at"]
    if br is None:
        return tuple(arch), None
    arch.append(("pc", br - CODE))
    flags = uc.reg_read(UC_X86_REG_EFLAGS)
    st["seen"] = flip + 1                     # so the hook does not stop on br again
    flip_saved = st["stop_at"]
    # learn the architectural direction by executing the branch alone (no hook interference)
    st["wp"] = True; st["n"] = -10**9         # hook inert for this one step
    uc.emu_start(br, end, count=1)
    taken, fall = jcc[br]
    nxt = uc.reg_read(UC_X86_REG_RIP)
    other = fall if nxt == taken else taken
    st["n"] = 0
    wrong.clear()
    try:
        uc.emu_start(other, end + 1, count=WINDOW + 1)
    except UcError:
        pass                                  # a wrong-path fault ends the window
    return tuple(arch), wrong


def n_branches(code: bytes, inp: bytes) -> int:
    jcc = jcc_targets(code)
    arch, _ = run(code, inp)
    return sum(1 for t in arch if t[0] == "pc" and t[1] + CODE in jcc)


def windows(code: bytes, inp: bytes) -> tuple[tuple, list[list]]:
    arch, _ = run(code, inp)
    wps = []
    for f in range(n_branches(code, inp)):
        _, wp = run(code, inp, flip=f)
        wps.append(wp or [])
    return arch, wps


# ---------------------------------------------------------------- inputs / words ------------
def word_off(kind: str, idx: int) -> int:
    return 0x2000 + 8 * idx if kind == "reg" else 8 * idx


def with_word(inp: bytes, off: int, v: int) -> bytes:
    b = bytearray(inp)
    b[off:off + 8] = v.to_bytes(8, "little")
    return bytes(b)


def lset(off: int) -> int:
    return (off % 0x1000) // 64


def class_members(report: str) -> list[int]:
    return sorted({int(m) for m in re.findall(r"^Input #(\d+)", report, re.M)})


def candidates(inputs: list[bytes], members: list[int]) -> list[tuple[str, int]]:
    out = []
    def differs(off):
        return len({inputs[m][off:off + 8] for m in members}) > 1
    for i in range(7):
        if differs(word_off("reg", i)):
            out.append(("reg", i))
    for q in range(0x2000 // 8):
        if differs(q * 8):
            out.append(("mem", q))
    return out


def dependent_access(code, base, off, rng):
    """For one candidate word: (qualifies, flip, index, kind) of the first wrong-path access whose
    address moves with the word; arch trace must not move."""
    arch0, wps0 = windows(code, base)
    vals = [rng.getrandbits(64) for _ in range(VARY)]
    runs = [windows(code, with_word(base, off, v)) for v in vals]
    if any(a != arch0 for a, _ in runs):
        return None, "moves_correct_path"
    for f, wp0 in enumerate(wps0):
        for i, acc in enumerate(wp0):
            alts = [w[f][i] if f < len(w) and i < len(w[f]) else None for _, w in runs]
            if any(a is None or a[1] != acc[1] for a in alts):
                return (f, i, acc[0]), "ok"
    return None, "no_wrong_path_dependence"


def predict(code, inp, off, v, f, i):
    """Predicted set for plant value v, or None if the arch trace moves or the access vanishes."""
    arch0, _ = run(code, inp)
    planted = with_word(inp, off, v)
    arch, _ = run(code, planted)
    if arch != arch0:
        return None
    _, wp = run(code, planted, flip=f)
    if not wp or i >= len(wp):
        return None
    return lset(wp[i][1])


def static_excluded(code, inp, off, f, i, rng) -> set[int]:
    """Set 0, correct-path sets, secret-independent wrong-path sets."""
    arch, wps = windows(code, inp)
    ex = {0}
    ex |= {lset(t[1]) for t in arch if t[0] in "rw" and 0 <= t[1] < 0x2000}
    vals = [rng.getrandbits(64) for _ in range(VARY)]
    alt = [windows(code, with_word(inp, off, v))[1] for v in vals]
    for ff, wp in enumerate(wps):
        for ii, acc in enumerate(wp):
            moved = any(ff >= len(a) or ii >= len(a[ff]) or a[ff][ii][1] != acc[1] for a in alt)
            if not moved and 0 <= acc[1] < 0x2000:
                ex.add(lset(acc[1]))
    return ex


# ---------------------------------------------------------------- wrapper .S ----------------
WRAP_HEAD = """/* GENERATED by lift.py. PROTOTYPE, throwaway. Program: {src} */
#include "../sym.h"
    .intel_syntax noprefix
    .data
    .p2align 3
saved_rsp: .quad 0
    .text
    .globl S(rvzr_run)
/* void rvzr_run(uint8_t *r14, uint8_t *flush_base)
 * ONE entry for training and measured runs, so the branch history into the program is the
 * same: training passes a dummy 8 KB buffer as flush_base, the measured run passes r14.
 * (i5 run 261204_154048: separate train/measure entries made test 1 look like test 2.) */
S(rvzr_run):
    push rbx
    push rbp
    push r12
    push r13
    push r14
    push r15
    mov qword ptr [rip + saved_rsp], rsp
    mov r14, rdi
    mov r15, rsi
    xor r8d, r8d
    xor r9d, r9d
    xor r10d, r10d
    xor r11d, r11d
    xor r12d, r12d
    xor r13d, r13d
    lea rsp, [r14 + 0x2000]
    pop rax
    pop rbx
    pop rcx
    pop rdx
    pop rsi
    pop rdi
    popfq
    lea rsp, [r14 + 0xff8]
    mov rbp, rsp
    .set off, 0
    .rept 128
    clflush byte ptr [r15 + off]
    .set off, off + 64
    .endr
    mfence
    .rept 135
    lfence
    .endr
    lfence
/* ---- program body ---- */
"""
WRAP_TAIL = """/* ---- end of body ---- */
    mov rsp, qword ptr [rip + saved_rsp]
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbp
    pop rbx
    ret
#ifndef __APPLE__
    .section .note.GNU-stack,"",@progbits
#endif
"""


# ---------------------------------------------------------------- driver --------------------
def lift_group(gdir: Path) -> dict:
    viol = gdir / "violation"
    report = (viol / "report.txt").read_text()
    members = class_members(report)
    inputs = [p.read_bytes() for p in sorted(viol.glob("input_*.bin"))]
    k = members[0]
    rng = random.Random(20261202)
    orig = assemble_flat(body_lines((gdir / "variants/original/program.asm").read_text()))
    summary = {"group": gdir.name, "class": gdir.parent.name, "members": members, "k": k,
               "n_inputs": len(inputs), "n_cond_branches_arch": n_branches(orig, inputs[k])}
    cands = candidates(inputs, members)
    summary["n_candidates"] = len(cands)
    found, reasons = [], {}
    for kind, idx in cands:
        hit, why = dependent_access(orig, inputs[k], word_off(kind, idx), rng)
        reasons[why] = reasons.get(why, 0) + 1
        if hit:
            found.append({"kind": kind, "idx": idx,
                          "name": REG_NAMES[idx] if kind == "reg" else f"sandbox+0x{8 * idx:x}",
                          "flip": hit[0], "access": hit[1], "access_kind": hit[2]})
    summary["candidate_outcomes"] = reasons
    summary["qualifying_words"] = [w["name"] for w in found]
    if not found:
        summary["verdict"] = "not_wrappable_no_speculative_secret"
        return summary
    # Tie-break (amended 2026-12-02 with the owner): most reachable scorable sets first, then
    # registers before sandbox words, then lowest offset. The written rule (registers, offset)
    # picked a word reaching 2 sets on the V1 prototype group, which can never clear the threshold.
    for w in found:
        off_w = word_off(w["kind"], w["idx"])
        ex_w = static_excluded(orig, inputs[k], off_w, w["flip"], w["access"], random.Random(1))
        r3, reach = random.Random(2), set()
        for _ in range(REACH_TRIES):
            s_ = predict(orig, inputs[k], off_w, r3.getrandbits(64), w["flip"], w["access"])
            if s_ is not None:
                reach.add(s_)
        w["reach_scorable"] = len(reach - ex_w)
    found.sort(key=lambda w: (-w["reach_scorable"], w["kind"] != "reg", w["idx"]))
    summary["qualifying_words"] = [(w["name"], w["reach_scorable"]) for w in found]
    w = found[0]
    summary["secret_word"] = w
    if w["access_kind"] != "r":
        summary["verdict"] = "not_wrappable_no_observable_transmit"
        return summary
    off = word_off(w["kind"], w["idx"])
    BUILD.mkdir(exist_ok=True)
    summary["variants"] = {}
    for vdir in sorted((gdir / "variants").iterdir()):
        lines = body_lines((vdir / "program.asm").read_text())
        code = assemble_flat(lines)
        # the access index may shift in a fenced variant? no: lfence has no memory access
        ex = static_excluded(code, inputs[k], off, w["flip"], w["access"], rng)
        table: dict[int, list[int]] = {}
        r2 = random.Random(f"{gdir.name}/{vdir.name}")
        for _ in range(TABLE_TRIES):
            v = r2.getrandbits(64)
            s = predict(code, inputs[k], off, v, w["flip"], w["access"])
            if s is None or s in ex:
                continue
            if len(table.setdefault(s, [])) < TABLE_PER_SET:
                table[s].append(v)
            if len(table) == 64 - len(ex) and all(len(x) == TABLE_PER_SET for x in table.values()):
                break
        tag = f"{summary['class']}_{gdir.name}_{vdir.name}"
        (BUILD / f"{tag}.S").write_text(WRAP_HEAD.format(src=vdir / "program.asm")
                                        + "\n".join("    " + l if not l.endswith(":") else l for l in lines)
                                        + "\n" + WRAP_TAIL)
        with open(BUILD / f"{tag}.plan", "w") as fh:
            fh.write(f"input_dir {viol.resolve().relative_to(HERE.resolve())}\nk {k}\nword_off {off}\n")
            rec = int.from_bytes(inputs[k][off:off + 8], "little")
            base_set = predict(code, inputs[k], off, rec, w["flip"], w["access"])
            fh.write(f"base_set {-1 if base_set is None else base_set}\n")
            fh.write("excluded " + " ".join(map(str, sorted(ex))) + "\n")
            for s in sorted(table):
                for v in table[s]:
                    fh.write(f"plant {s} {v}\n")
        summary["variants"][vdir.name] = {"tag": tag, "static_excluded": sorted(ex),
                                         "plantable_sets": len(table),
                                         "emulator_predicts_recovery": bool(table)}
    summary["verdict"] = "wrappable"
    return summary


def main():
    out = []
    for g in sys.argv[1:]:
        s = lift_group(Path(g))
        print(json.dumps(s, indent=1))
        out.append(s)
    BUILD.mkdir(exist_ok=True)
    (BUILD / "lift_summary.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
