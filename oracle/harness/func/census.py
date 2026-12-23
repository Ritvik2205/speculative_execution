#!/usr/bin/env python3
"""Which real functions hold a whole bounds-check-bypass chain of their own?

Walks the paths of a function with a small symbolic evaluator (no solver, no concrete values) and
reports every chain
    bound   a relational conditional branch whose compare uses X
    access  a later load whose address uses X (X = an argument or a value loaded from memory)
    transmit a later load or store whose address uses the value the access returned
A chain is a CANDIDATE, never a label: nothing here shows that the path is feasible, that X is
attacker-controlled in the program, or that the window is long enough. Hardware decides.

Values are symbol + constant where that is exact (so -O0 stack slots resolve), otherwise a new symbol
carrying the set of symbols it was computed from. Memory is keyed by (symbol, offset); a store
through an unrelated pointer is assumed not to alias. Each path visits an instruction at most twice
and ends at a call.

    python3 -m oracle.harness.func.census <functions.jsonl>... --out <census.jsonl>
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
from pathlib import Path

import capstone as cs
from capstone import x86_const as X

from oracle.harness.func import corpus as C

VERSION = "func-census@2"           # @2 only adds bound_sites; same functions, same chains
MAX_PATHS, MAX_STEPS, MAX_VISITS = 256, 400, 2
ARGS = ("rdi", "rsi", "rdx", "rcx", "r8", "r9")
RELATIONAL = {"ja", "jae", "jb", "jbe", "jg", "jge", "jl", "jle", "js", "jns"}
MD = cs.Cs(cs.CS_ARCH_X86, cs.CS_MODE_64)
MD.detail = True

_P = {}
for _r in "abcd":
    for _n in (f"r{_r}x", f"e{_r}x", f"{_r}x", f"{_r}l", f"{_r}h"):
        _P[_n] = f"r{_r}x"
for _r in ("si", "di", "bp", "sp"):
    for _n in ("r" + _r, "e" + _r, _r, _r + "l"):
        _P[_n] = "r" + _r
for _i in range(8, 16):
    for _s in ("", "d", "w", "b"):
        _P[f"r{_i}{_s}"] = f"r{_i}"


class Path_:
    """One path's state. A value is (symbol or None, offset). deps[s] = symbols s was computed from,
    s included; a load's address symbols are kept apart in addr[s]."""

    def __init__(self):
        self.regs, self.mem, self.flags = {}, {}, frozenset()
        self.deps, self.addr, self.kind, self.site = {}, {}, {}, {}
        self.bounds, self.events, self.visits = [], [], {}
        for r in list(ARGS) + ["rsp", "rbp", "rbx", "r12", "r13", "r14", "r15", "rax", "r10", "r11"]:
            self.new(r, "arg" if r in ARGS else "reg")
            self.regs[r] = (r, 0)

    def clone(self):
        p = object.__new__(Path_)
        for k, v in self.__dict__.items():
            setattr(p, k, v.copy() if isinstance(v, (dict, list)) else v)
        return p

    def new(self, s, kind, deps=frozenset(), addr=frozenset()):
        self.deps[s] = frozenset(deps) | {s}
        self.kind[s] = kind
        self.addr[s] = frozenset(addr)
        return (s, 0)

    def d(self, v):
        return self.deps[v[0]] if v[0] is not None else frozenset()


def _parent(i, r):
    return _P.get(i.reg_name(r))


def _address(p, i, o):
    """Address value of a memory operand and the symbols in its index part."""
    m = o.mem
    if m.base == X.X86_REG_RIP:
        return ("rip", i.address + i.size + m.disp), frozenset()
    b = p.regs.get(_parent(i, m.base), (None, 0)) if m.base else (None, 0)
    x = p.regs.get(_parent(i, m.index), (None, 0)) if m.index else (None, 0)
    if x[0] is None:
        return (b[0], b[1] + x[1] * m.scale + m.disp), frozenset()
    if b[0] is None and m.scale == 1:
        return (x[0], x[1] + b[1] + m.disp), frozenset()
    s = ("sum", b[0], b[1], x[0], x[1], m.scale)
    if s not in p.deps:
        p.new(s, "op", p.d(b) | p.d(x))
    return (s, m.disp), p.d(x)


def _step(p, i, n):
    ops, mn = i.operands, i.mnemonic
    if i.id in (X.X86_INS_NOP, X.X86_INS_ENDBR64):
        return

    def load(o):
        a, idx = _address(p, i, o)
        if a in p.mem:
            v = p.mem[a]
        else:
            v = p.new(("ld", n, len(p.events)), "load", (), p.d(a))
            p.site[v[0]] = i.address
            p.mem[a] = v
        if a[0] not in ("rsp", "rbp0"):
            p.events.append(("load", n, i.address, a, v, p.d(a), idx))
        return v

    def get(o):
        if o.type == X.X86_OP_IMM:
            return (None, o.imm)
        if o.type == X.X86_OP_REG:
            return p.regs.get(_parent(i, o.reg), (None, 0))
        return load(o)

    def put(o, v):
        if o.type == X.X86_OP_REG:
            r = _parent(i, o.reg)
            if r:
                if o.size < 4:                       # low part written: old bits stay
                    old = p.regs.get(r, (None, 0))
                    if old[0] is not None and old[0] != v[0]:
                        v = p.new(("part", n, r), "op", p.d(old) | p.d(v))
                p.regs[r] = v
        else:
            a, idx = _address(p, i, o)
            if a[0] != "rsp":
                p.events.append(("store", n, i.address, a, None, p.d(a), idx))
            p.mem[a] = v

    def op(*vs):
        dep = frozenset().union(*(p.d(v) for v in vs)) if vs else frozenset()
        return p.new(("op", n), "op", dep) if dep else (None, 0)

    if mn == "push":
        v = get(ops[0])
        s = p.regs["rsp"]
        p.regs["rsp"] = (s[0], s[1] - 8)
        p.mem[p.regs["rsp"]] = v
    elif mn == "pop":
        s = p.regs["rsp"]
        put(ops[0], p.mem.get(s, (None, 0)))
        p.regs["rsp"] = (s[0], s[1] + 8)
    elif mn == "leave":
        b = p.regs["rbp"]
        p.regs["rbp"] = p.mem.get(b, (None, 0))
        p.regs["rsp"] = (b[0], b[1] + 8)
    elif mn.startswith("mov") and len(ops) == 2:
        put(ops[0], get(ops[1]))
    elif mn == "lea":
        put(ops[0], _address(p, i, ops[1])[0])
    elif mn in ("add", "sub") and len(ops) == 2:
        a, b = get(ops[0]), get(ops[1])
        sg = 1 if mn == "add" else -1
        if b[0] is None:
            v = (a[0], a[1] + sg * b[1])
        elif a[0] is None and sg == 1:
            v = (b[0], a[1] + b[1])
        elif sg == -1 and a[0] == b[0]:
            v = (None, a[1] - b[1])
        else:
            v = op(a, b)
        put(ops[0], v)
        p.flags = p.d(a) | p.d(b)
    elif mn in ("inc", "dec"):
        a = get(ops[0])
        put(ops[0], (a[0], a[1] + (1 if mn == "inc" else -1)))
        p.flags = p.d(a)
    elif mn in ("cmp", "test"):
        p.flags = p.d(get(ops[0])) | p.d(get(ops[1]))
    elif mn in ("cdqe", "cwde", "cbw"):
        pass
    elif mn in ("cdq", "cqo"):
        p.regs["rdx"] = op(p.regs["rax"])
    elif mn in ("xor", "sub") and ops[0].type == ops[1].type == X.X86_OP_REG and ops[0].reg == ops[1].reg:
        put(ops[0], (None, 0))
        p.flags = frozenset()
    elif mn == "sbb" and ops[0].type == ops[1].type == X.X86_OP_REG and ops[0].reg == ops[1].reg:
        put(ops[0], p.new(("op", n), "op", p.flags))
    elif mn.startswith("set"):
        put(ops[0], p.new(("op", n), "op", p.flags) if p.flags else (None, 0))
    elif mn.startswith("cmov"):
        v = p.new(("op", n), "op", p.d(get(ops[0])) | p.d(get(ops[1])) | p.flags)
        put(ops[0], v)
    elif mn == "xchg":
        a, b = get(ops[0]), get(ops[1])
        put(ops[0], b), put(ops[1], a)
    elif mn in ("mul", "imul", "div", "idiv") and len(ops) == 1:
        v = op(get(ops[0]), p.regs["rax"])
        p.regs["rax"] = p.regs["rdx"] = v
    elif ops:
        rd = [o for o in ops if o.access & cs.CS_AC_READ or o.type == X.X86_OP_IMM]
        v = op(*[get(o) for o in rd])
        if ops[0].access & cs.CS_AC_WRITE:
            put(ops[0], v)
        p.flags = p.d(v)


def chains(code: bytes) -> tuple[list[dict], dict]:
    insns = {i.address: i for i in MD.disasm(code, 0)}
    found: dict[tuple, dict] = {}
    ptr: set = set()                    # arguments and load sites whose value is used as an address base
    work, paths, cut = [(Path_(), 0)], 0, 0
    while work and paths < MAX_PATHS:
        p, pc = work.pop()
        paths += 1
        for _ in range(MAX_STEPS):
            i = insns.get(pc)
            if i is None or i.mnemonic == "ret":
                break
            k = p.visits.get(pc, 0)
            if k >= MAX_VISITS:
                break
            p.visits[pc] = k + 1
            if i.mnemonic == "call":                 # stubbed: nothing after it on this path counts
                break
            n = sum(p.visits.values())
            if i.group(cs.CS_GRP_JUMP):
                tgt = i.operands[0].imm
                if i.mnemonic == "jmp":
                    pc = tgt
                    continue
                if i.mnemonic in RELATIONAL and p.flags:
                    p.bounds.append((n, pc, i.mnemonic, p.flags))
                q = p.clone()
                work.append((q, tgt))
                pc += i.size
                continue
            _step(p, i, n)
            pc += i.size
        else:
            cut += 1
        _collect(p, found)
        for e in p.events:
            s, off = e[3]
            s = s[1] if isinstance(s, tuple) and s[0] == "sum" else s
            if s in p.kind and p.kind[s] in ("arg", "load") and abs(off) < C.SYM_BASE:
                ptr.add(("load", p.site[s]) if s in p.site else ("arg", s))
    return list(found.values()), {"pointers": sorted(ptr, key=str), "paths": paths, "truncated": bool(work) or cut > 0}


def _collect(p, found):
    """bound -> access -> transmit on this path. deps[] never crosses a load, addr[] is the crossing."""
    reach: dict = {}

    def through(syms):                # loads whose value reaches these symbols, across later loads too
        out = set()
        st = list(syms)
        while st:
            s = st.pop()
            if s in out:
                continue
            out.add(s)
            st += list(p.addr[s])
        return out

    loads = [e for e in p.events if e[0] == "load" and e[4][0] is not None and p.kind[e[4][0]] == "load"]
    for a in loads:
        # X must index the access; a plain pointer + constant is a separate kind
        for bn, bpc, bmn, bflags in p.bounds:
            if bn >= a[1]:
                break
            xs = {s for s in a[5] & bflags if p.kind[s] in ("arg", "load")}
            if not xs:
                continue
            pure = a[3][0] in xs and abs(a[3][1]) < C.SYM_BASE      # a table at a link-time address is an index
            v = a[4][0]
            for t in p.events:
                if t[1] <= a[1]:
                    continue
                key = (bpc, a[2], t[2])
                if key in found and not (found[key]["access_kind"] == "pointer" and not pure):
                    continue
                if key not in reach:
                    reach[key] = t[5]
                if v not in through(reach[key]):
                    continue
                other = bflags - a[5]
                found[key] = {
                    "bound_pc": bpc, "bound": bmn, "access_pc": a[2], "transmit_pc": t[2], "transmit": t[0],
                    "access_kind": "pointer" if pure else "index",
                    "use": "pointer" if t[3][0] == v else "index",
                    "x_from": sorted({p.kind[s] for s in xs}),
                    "x": sorted({("load", p.site[s]) if s in p.site else ("arg", s) for s in xs}, key=str),
                    "bound_from": "memory" if any(p.kind[s] == "load" for s in other) else
                                  "register" if any(p.kind[s] == "arg" for s in other) else "constant",
                    # load sites the compare's other side was computed from: what the driver flushes
                    "bound_sites": sorted({p.site[s] for s in other if s in p.site}),
                    "direct": v in t[5], "steps": t[1] - bn,
                    "branches_between": sum(bn < b[0] < t[1] for b in p.bounds)}


def _job(batch):
    out = []
    for r, c in zip(batch, C.assemble([r["text"] for r in batch])):
        o = {k: r[k] for k in r if k not in ("text",)}
        if c is None:
            o["status"] = "does not assemble"
        else:
            try:
                ch, st = chains(c[0])
                o.update(status="ok", bytes=len(c[0]), chains=ch, **st)
            except Exception as e:                       # reported, never dropped
                o["status"] = f"error: {type(e).__name__}: {e}"
        out.append(o)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("functions", nargs="+")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args(argv)
    rows = [json.loads(l) for f in a.functions for l in open(f)]
    n = 40
    st, pk = collections.Counter(), collections.Counter()
    with open(a.out, "w") as f, cf.ProcessPoolExecutor(a.workers) as ex:
        for out in ex.map(_job, [rows[i:i + n] for i in range(0, len(rows), n)]):
            for o in out:
                f.write(json.dumps(o) + "\n")
                st[o["status"]] += 1
                kinds = {c["access_kind"] for c in o.get("chains", ()) if c["transmit"] == "load"}
                if "index" in kinds:
                    pk[o["package"], o["opt"]] += 1
                    st["with an indexed load chain, function also calls"] += o["calls"] > 0
                st["with an indexed load chain"] += "index" in kinds
                st["with only a pointer-walk load chain"] += kinds == {"pointer"}
                st["path walk truncated"] += o.get("truncated", False)
    print(*(f"{v:6d}  {k}" for k, v in st.most_common()), sep="\n")
    print(dict(pk))


if __name__ == "__main__":
    main()
