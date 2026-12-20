"""Concrete re-execution of a Spectector counterexample (muasm listing + Case A/B confs).

Replicates muasm_semantics.pl (always-mispredict, nested speculation, window
decremented per instruction, spbarr zeroes windows) on concrete values, to find
the first speculative observation that differs between Case A and Case B.
"""
import re

M64 = (1 << 64) - 1


def s64(x):
    x &= M64
    return x - (1 << 64) if x >> 63 else x


TOK = re.compile(r"\s*(<x>|0x[0-9a-fA-F]+|\d+|[a-z_][a-z0-9_]*|/\\|\\/|\\=|=<|>=|<<|>>|[-+*/#=<>(),])")
BIN = {"*": 400, "/": 400, "<<": 400, ">>": 400, "+": 500, "-": 500, "/\\": 500, "\\/": 500, "#": 500,
       "=": 700, "\\=": 700, "<": 700, ">": 700, "=<": 700, ">=": 700}


def tokenize(s):
    out, i = [], 0
    s = s.strip()
    while i < len(s):
        m = TOK.match(s, i)
        if not m:
            raise ValueError(f"tok {s!r} at {i}")
        out.append(m.group(1))
        i = m.end()
    return out


class P:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def nx(self):
        x = self.t[self.i]
        self.i += 1
        return x

    def expr(self, maxp=1200):
        left = self.prefix()
        while True:
            op = self.peek()
            if op not in BIN or BIN[op] > maxp:
                return left
            p = BIN[op]
            self.nx()
            right = self.expr(p - 1)  # yfx: left assoc
            left = (op, left, right)

    def prefix(self):
        t = self.nx()
        if t == "-":
            return ("neg", self.expr(200))
        if t == "+":
            return self.expr(200)
        if t == "(":
            e = self.expr()
            assert self.nx() == ")"
            return e
        if re.fullmatch(r"0x[0-9a-fA-F]+|\d+", t):
            return ("num", int(t, 0))
        if self.peek() == "(":
            self.nx()
            args = [self.expr(999)]
            while self.peek() == ",":
                self.nx()
                args.append(self.expr(999))
            assert self.nx() == ")"
            return ("fn", t, args)
        return ("reg", t)


def parse_expr(s):
    p = P(tokenize(s))
    e = p.expr()
    assert p.peek() is None, s
    return e


def ev(e, regs):
    k = e[0]
    if k == "num":
        return e[1] & M64
    if k == "reg":
        return regs.get(e[1], 0) & M64
    if k == "neg":
        return (-ev(e[1], regs)) & M64
    if k == "fn":
        a = [ev(x, regs) for x in e[2]]
        n = e[1]
        if n == "ashr":
            return (s64(a[0]) >> min(a[1], 64)) & M64
        if n == "ug":
            return int(a[0] > a[1])
        if n == "ul":
            return int(a[0] < a[1])
        if n == "uge":
            return int(a[0] >= a[1])
        if n == "ule":
            return int(a[0] <= a[1])
        raise ValueError(n)
    a, b = ev(e[1], regs), ev(e[2], regs)
    op = k
    if op == "+": return (a + b) & M64
    if op == "-": return (a - b) & M64
    if op == "*": return (a * b) & M64
    if op == "/": return (s64(a) // s64(b) if b else 0) & M64
    if op == "<<": return (a << b) & M64 if b < 64 else 0
    if op == ">>": return a >> b if b < 64 else 0
    if op == "/\\": return a & b
    if op == "\\/": return a | b
    if op == "#": return a ^ b
    if op == "=": return int(a == b)
    if op == "\\=": return int(a != b)
    if op == "<": return int(s64(a) < s64(b))
    if op == ">": return int(s64(a) > s64(b))
    if op == "=<": return int(s64(a) <= s64(b))
    if op == ">=": return int(s64(a) >= s64(b))
    raise ValueError(op)


def split_args(s):
    depth, cur, out = 0, "", []
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def parse_stmt(s):
    s = s.strip()
    if s in ("skip", "spbarr"):
        return (s,)
    m = re.fullmatch(r"(load|store|beqz|jmp|cmov)\((.*)\)", s)
    if m:
        op, inner = m.group(1), m.group(2)
        if op == "cmov":
            c, rest = split_args(inner)[0], ",".join(split_args(inner)[1:])
            d, e = rest.split("<-", 1)
            return ("cmov", c.strip(), d.strip(), parse_expr(e))
        a = split_args(inner)
        if op == "load":
            return ("load", a[0].strip(), parse_expr(a[1]))
        if op == "store":
            return ("store", parse_expr(a[0]), parse_expr(a[1]))
        if op == "beqz":
            return ("beqz", a[0].strip(), int(a[1]))
        if op == "jmp":
            return ("jmp", parse_expr(a[0]))
    d, e = s.split("<-", 1)
    return ("set", d.strip(), parse_expr(e))


def parse_listing(text):
    prog = {}
    lines = text.split("\n")
    i = lines.index("program:") + 1
    while i < len(lines):
        m = re.match(r"^\s+(\d+): (.*)$", lines[i])
        if not m:
            break
        prog[int(m.group(1))] = (m.group(2), parse_stmt(m.group(2)))
        i += 1
    return prog


def run(prog, regs, mem, window=200, steps=100000):
    """Returns list of observations (kind, value, pc, spec_stack_branch_pcs)."""
    obs = []
    pc = 0
    regs = dict(regs)
    mem = dict(mem)
    S = []  # list of [n, L, saved(pc_branch, regs, mem), goodL, branch_pc]
    ctr = 0
    t = steps

    def stop(p):
        return p not in prog

    def enabled():
        return not S or S[-1][0] > 0

    def stack():
        return tuple(s[4] for s in S)

    while t > 0:
        if stop(pc) and not S:
            break
        if enabled():
            ins = None if stop(pc) else prog[pc][1]
            if ins is not None and ins[0] in ("beqz", "jmp"):
                # Se-Jump
                if ins[0] == "beqz":
                    v = regs.get(ins[1], 0) & M64
                    good = ins[2] if v == 0 else pc + 1
                    L = pc + 1 if v == 0 else ins[2]
                    n = (S[-1][0] - 1 if S[-1][0] > 0 else 0) if S else window
                else:
                    good = L = ev(ins[1], regs)
                    n = 0
                obs.append(("pc", L, pc, stack()))
                S.append([n, L, (dict(regs), dict(mem)), good, pc])
                pc = L
            else:
                # Se-NoJump
                if not stop(pc):
                    pc = step(prog, pc, regs, mem, obs, stack())
                    if ins[0] == "spbarr":
                        for s in S:
                            pass
                        if S:
                            S[-1][0] = 0
                    elif S:
                        S[-1][0] = max(0, S[-1][0] - 1)
                else:
                    if S:
                        S[-1][0] = max(0, S[-1][0] - 1)
        else:
            top = S.pop()
            if top[1] == top[3]:
                pass  # commit
            else:
                regs, mem = dict(top[2][0]), dict(top[2][1])
                pc = top[3]
                obs.append(("pc", pc, top[4], stack()))
        if not stop(pc):
            t -= 1
    return obs


def step(prog, pc, regs, mem, obs, st):
    ins = prog[pc][1]
    k = ins[0]
    if k == "set":
        regs[ins[1]] = ev(ins[2], regs)
    elif k == "cmov":
        if regs.get(ins[1], 0) & M64:
            regs[ins[2]] = ev(ins[3], regs)
    elif k == "load":
        a = ev(ins[2], regs)
        obs.append(("load", a, pc, st))
        regs[ins[1]] = mem.get(a, 0)
    elif k == "store":
        v = ev(ins[1], regs)
        a = ev(ins[2], regs)
        mem[a] = v
        obs.append(("store", a, pc, st))
    return pc + 1


def parse_val(v):
    v = v.strip()
    return int(v, 0) & M64 if not v.startswith("-") else (-int(v[1:], 0)) & M64


def parse_kv(s):
    out = {}
    for part in s.strip()[1:-1].split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def counterexample(text):
    """First unsafe path's Case A / Case B as (regs, mem) concrete."""
    lines = text.split("\n")
    idx = next(i for i, l in enumerate(lines) if l.startswith("[path is unsafe, showing counter-example"))
    asg = {k: parse_val(v) for k, v in parse_kv(lines[idx + 2]).items()}
    out = []
    for case in ("Case A:", "Case B:"):
        j = next(i for i in range(idx, len(lines)) if lines[i].strip() == case)
        m = parse_kv(lines[j + 2].strip()[2:])
        a = parse_kv(lines[j + 3].strip()[2:])

        def val(x):
            x = x.strip()
            if re.fullmatch(r"-?(0x[0-9a-fA-F]+|\d+)", x):
                return parse_val(x)
            return asg.get(x, 0)
        mem = {parse_val(k): val(v) for k, v in m.items()}
        regs = {k: val(v) for k, v in a.items() if k != "pc"}
        out.append((regs, mem))
    win = int(re.search(r"window_size=(\d+)", text).group(1))
    return out, win
