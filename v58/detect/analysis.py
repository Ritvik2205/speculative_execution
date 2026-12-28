"""Program-analysis reference, not trained: the census chain (bound, access, transmit) with fences taken into account.

A fence closes a chain on a path if it runs after the last load the bound's compare waits for and before the
transmit. A fence that runs before that load does not: the branch still waits for memory after it. A compare that
waits for no load is given the branch itself as start. The score is the number of chains left open on some path;
a program is flagged when it is above 0. Masks and conditional-move clamps are ignored, as in the census: a template
program whose slow path holds a clamped copy of the access keeps an open chain there.
"""
from __future__ import annotations

import concurrent.futures as cf

from capstone import x86_const as X
import capstone as cs

from oracle.harness.func import census as S
from oracle.harness.func import corpus as C


def _open_chains(p, out: set) -> None:
    def through(syms):
        seen, st = set(), list(syms)
        while st:
            s = st.pop()
            if s not in seen:
                seen.add(s)
                st += list(p.addr[s])
        return seen

    loads = [e for e in p.events if e[0] == "load" and e[4][0] is not None and p.kind[e[4][0]] == "load"]
    reach = {}
    for a in loads:
        for bn, bpc, _, bflags in p.bounds:
            if bn >= a[1]:
                break
            if not any(p.kind[s] in ("arg", "load") for s in a[5] & bflags):
                continue
            waits = (bflags - a[5]) or bflags
            start = max((e[1] for e in loads if e[4][0] in waits and e[1] < bn), default=bn)
            for t in p.events:
                if t[1] <= a[1] or (bpc, a[2], t[2]) in out or any(start < f < t[1] for f in p.fences):
                    continue
                if (k := id(t)) not in reach:
                    reach[k] = through(t[5])
                if a[4][0] in reach[k]:
                    out.add((bpc, a[2], t[2]))


def open_chains(code: bytes) -> int:
    """The path walk of census.chains, with the place of every fence kept."""
    insns = {i.address: i for i in S.MD.disasm(code, 0)}
    first = S.Path_()
    first.fences = []
    out, work, paths = set(), [(first, 0)], 0
    while work and paths < S.MAX_PATHS:
        p, pc = work.pop()
        paths += 1
        for _ in range(S.MAX_STEPS):
            i = insns.get(pc)
            if i is None or i.mnemonic in ("ret", "call") or p.visits.get(pc, 0) >= S.MAX_VISITS:
                break
            p.visits[pc] = p.visits.get(pc, 0) + 1
            n = sum(p.visits.values())
            if i.group(cs.CS_GRP_JUMP):
                if i.operands[0].type != X.X86_OP_IMM:
                    break
                if i.mnemonic == "jmp":
                    pc = i.operands[0].imm
                    continue
                if i.mnemonic in S.RELATIONAL and p.flags:
                    p.bounds.append((n, pc, i.mnemonic, p.flags))
                work.append((p.clone(), i.operands[0].imm))
            elif i.mnemonic == "lfence":
                p.fences.append(n)
            else:
                S._step(p, i, n)
            pc += i.size
        _open_chains(p, out)
    return len(out)


def _batch(texts):
    return [None if c is None else open_chains(c[0]) for c in C.assemble(texts)]


def scores(texts: list[list[str]], workers: int = 6) -> list[int | None]:
    parts = [texts[i:i + 50] for i in range(0, len(texts), 50)]
    with cf.ProcessPoolExecutor(workers) as ex:
        return [x for r in ex.map(_batch, parts) for x in r]
