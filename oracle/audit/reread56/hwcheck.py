"""Per-program reading aid for ticket 56.

For each disagreement program:
  1. replay Spectector's counterexample (re-run output) to find the mispredicted
     branch(es) and the first differing speculative observation (sink);
  2. map both back to the hardware program (original Revizor text, AT&T);
  3. on Revizor's recorded inputs, in Unicorn: architectural contract trace
     (CT-SEQ: pc + load/store addresses) -> input classes; then force the
     misprediction of the same branch and run the wrong path (stop at lfence or
     after W instructions), collecting L1D set indices (Prime+Probe view);
  4. say whether any class has two inputs whose (arch U spec) set bitmap differs
     (= Revizor's own inputs could expose that path if the i5 executed it).
"""
import sys, json, glob, re, struct, collections
from pathlib import Path
ROOT = Path("/Users/ritvikgupta/SpecExec")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, "/private/tmp/claude-501/s/011713568310/scratchpad")
import analyse as AN
from oracle.audit import hw_spectector as H
from oracle.translate import rewrite_equiv as E
from oracle.translate.flags import rewrite as frewrite
from oracle.translate.rewrite_programs import recorded_dir
from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_HOOK_CODE, UcError
from unicorn import x86_const as X
import capstone

CS = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)


def strip_instrs(text):
    out, cur = [], None
    for l in text.split("\n"):
        s = l.strip()
        m = re.match(r"^__rw_(\d+):$", s)
        if m:
            cur = int(m.group(1)); continue
        if s and not s.endswith(":") and not s.startswith(".") and not s.startswith("#"):
            out.append((s, cur))
    return out


class Spec:
    def __init__(self, marked_text):
        self.code, marks = E.assemble(marked_text)
        self.k_at = {E.CODE + off: k for k, off in marks.items()}
        self.at_k = {k: E.CODE + off for k, off in marks.items()}
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_64)
        size = (len(self.code) + 0xFFF) & ~0xFFF or 0x1000
        mu.mem_map(E.CODE, size); mu.mem_write(E.CODE, self.code)
        mu.mem_map(E.REGION[0], E.REGION[1]); mu.mem_map(E.STACK, 0x2000)
        self.end = E.CODE + len(self.code)
        mu.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, self._mem)
        mu.hook_add(UC_HOOK_CODE, self._code, begin=E.CODE, end=self.end)
        self.acc = []; self.ks = []; self.cur = None; self.phase = "arch"; self.nspec = 0; self.W = 10 ** 6; self.stop_at = None

    def _mem(self, uc, access, addr, sz, value, _):
        self.acc.append((self.phase, "R" if access == 16 else "W", addr, self.cur, self.nspec))

    def _code(self, uc, addr, sz, _):
        if addr == self.end or addr == self.stop_at:
            uc.emu_stop()
            return
        k = self.k_at.get(addr)
        if k is not None:
            self.cur = k
            self.ks.append((self.phase, k))
            if self.phase == "spec":
                self.nspec += 1
                b = bytes(uc.mem_read(addr, sz))
                if b"\x0f\xae\xe8" in b or self.nspec > self.W:
                    uc.emu_stop()

    def reset(self, inp):
        mu = self.mu
        mu.mem_write(E.REGION[0], bytes(E.REGION[1])); mu.mem_write(E.R14, inp.mem)
        mu.mem_write(E.STACK, bytes(0x2000))
        for r in E.GPR.values(): mu.reg_write(r, 0)
        for r, v in inp.regs.items(): mu.reg_write(E.GPR[r], v)
        mu.reg_write(E.GPR["r14"], E.R14); mu.reg_write(E.GPR["rsp"], E.STACK + 0x1000)
        mu.reg_write(E.GPR["rbp"], E.STACK + 0x1000)
        mu.reg_write(X.UC_X86_REG_EFLAGS, (inp.flags & E.STATUS) | 0x2)
        self.acc, self.ks, self.cur, self.phase, self.nspec, self.stop_at = [], [], None, "arch", 0, None

    def arch(self, inp):
        self.reset(inp)
        try:
            self.mu.emu_start(E.CODE, self.end + 16, count=20000)
        except UcError as e:
            return None
        return [k for _, k in self.ks], [(a[1], a[2]) for a in self.acc]

    def spec(self, inp, kb, W):
        """Run to the first instance of jcc kb, mispredict it, run the wrong path."""
        self.reset(inp)
        ja = self.at_k[kb]
        self.stop_at = ja
        try:
            self.mu.emu_start(E.CODE, self.end + 16, count=20000)
        except UcError:
            return None
        if self.mu.reg_read(X.UC_X86_REG_RIP) != ja:
            return {"reached": False}
        ins = next(CS.disasm(self.code[ja - E.CODE: ja - E.CODE + 16], ja))
        fall = ja + ins.size
        tgt = int(ins.op_str, 0)
        self.stop_at = None
        self.mu.emu_start(ja, self.end + 16, count=1)
        nxt = self.mu.reg_read(X.UC_X86_REG_RIP)
        taken = nxt == tgt and tgt != fall
        wrong = fall if taken else tgt
        arch_before = list(self.acc)
        self.phase, self.W, self.nspec = "spec", W, 0
        try:
            if wrong < self.end:
                self.mu.emu_start(wrong, self.end + 16, count=4000)
        except UcError as e:
            pass
        spec_acc = [a for a in self.acc if a[0] == "spec"]
        return {"reached": True, "taken": taken, "spec_acc": spec_acc,
                "spec_ks": [k for p, k in self.ks if p == "spec"]}


def sets(addrs):
    return frozenset(((a - E.R14) >> 6) & 63 for a in addrs)


def study(row, W=200):
    sha = row["program_sha256"]; sid = sha[:16]
    an, oa, ob, prog, mp, ins_rw = AN.analyse(sid)
    out = {"sid": sid, "variants": row["variants"], "group": row["group"]}
    if not an.get("diff"):
        out["error"] = "counterexample replay found no differing observation"
        return out
    progs = H.find_programs({sha})
    att, err = H.to_att(progs[sha])
    rwm = frewrite(att, markers=True)
    instrs = strip_instrs(rwm.text)
    npro = 8
    body = ins_rw[npro:]
    if [s for s, _ in instrs] != body:
        out["error"] = "marked rewrite differs from the run text"
        return out
    att_m = E._mark(att)
    orig = strip_instrs(att_m)
    def to_k(muasm_pc):
        i = mp[muasm_pc] - npro
        return instrs[i][1] if i >= 0 else None
    kind, addrA, sink_pc, stackb = an["diff"]["A"]
    ks = to_k(sink_pc)
    bks = [to_k(b) for b in stackb]
    out.update({"sink_rw": ins_rw[mp[sink_pc]], "sink_k": ks, "sink_orig": orig[ks][0] if ks is not None else None,
                "branch_ks": bks, "branch_orig": [orig[k][0] if k is not None else None for k in bks],
                "spectector_addr": [an["addrA"], an["addrB"]], "kind": kind})
    # lfence directly before the (first) mispredicted jcc in the hardware program?
    kb = bks[0] if bks else None
    if kb is not None:
        out["lfence_before_branch"] = kb > 0 and orig[kb - 1][0].startswith("lfence")
        # instructions between branch and sink along the text (rough distance)
    # Revizor recorded inputs
    cells = [c for c in H.plan_cells() if c["asm_sha256"] == sha]
    rd = recorded_dir(cells[0]) if cells else None
    out["recorded_dir"] = str(rd) if rd else None
    if not rd or kb is None:
        return out
    inputs = [E.load_revizor_input(p) for p in sorted(glob.glob(str(rd / "input_*.bin")))]
    out["n_inputs"] = len(inputs)
    S = Spec(att_m)
    classes = collections.defaultdict(list)
    dirs = collections.Counter()
    for j, inp in enumerate(inputs):
        a = S.arch(inp)
        if a is None:
            dirs["fault"] += 1
            continue
        cks, cacc = a
        sp = S.spec(inp, kb, W)
        if not sp or not sp.get("reached"):
            dirs["not_reached"] += 1
            classes[(tuple(cks), tuple(cacc))].append((j, sets(x for _, x in cacc), frozenset(), frozenset(), None))
            continue
        dirs["taken" if sp["taken"] else "not_taken"] += 1
        sa = sp["spec_acc"]
        sink = frozenset(((x[2] - E.R14) >> 6) & 63 for x in sa if x[3] == ks)
        dist = min((x[4] for x in sa if x[3] == ks), default=None)
        classes[(tuple(cks), tuple(cacc))].append(
            (j, sets(x for _, x in cacc), sets(x[2] for x in sa), sink, dist))
    out["branch_dirs"] = dict(dirs)
    multi = [v for v in classes.values() if len(v) > 1]
    out["n_classes"] = len(classes); out["n_multi_classes"] = len(multi)
    def differs(f):
        n = 0
        for v in multi:
            if len({f(x) for x in v}) > 1:
                n += 1
        return n
    out["classes_sink_set_differs"] = differs(lambda x: x[3])
    out["classes_hwtrace_differs_spec"] = differs(lambda x: x[1] | x[2])
    out["classes_sink_line_differs_exact"] = None
    dists = [x[4] for v in classes.values() for x in v if x[4] is not None]
    out["sink_reached_inputs"] = len(dists)
    out["sink_dist_min"] = min(dists) if dists else None
    # does the direction that Spectector mispredicts into ever occur architecturally?
    return out


if __name__ == "__main__":
    rows = [json.loads(l) for l in open(ROOT / "oracle/audit/results/pht_round6/disagreements.jsonl")]
    sel = sys.argv[1:] or [r["program_sha256"][:16] for r in rows]
    res = []
    for r in rows:
        if r["program_sha256"][:16] in sel:
            try:
                o = study(r)
            except Exception as e:
                import traceback
                o = {"sid": r["program_sha256"][:16], "error": repr(e), "tb": traceback.format_exc()[-800:]}
            res.append(o)
            print(json.dumps(o, default=str), flush=True)
    json.dump(res, open("/private/tmp/claude-501/s/011713568310/scratchpad/hwcheck.json", "w"), default=str, indent=1)


def x86_flags_cmp(c1, c2):
    """EFLAGS after `cmpq c2, c1` (c1 - c2)."""
    M = (1 << 64) - 1
    r = (c1 - c2) & M
    cf = int(c1 < c2)
    zf = int(r == 0)
    sf = r >> 63
    of = ((c1 ^ c2) & (c1 ^ r)) >> 63
    pf = int(bin(r & 0xFF).count("1") % 2 == 0)
    return cf | (pf << 2) | (zf << 6) | (sf << 7) | (of << 11)


def spectector_case_to_input(regs, mem):
    r14 = regs.get("r14", 0)
    base = 0x7f000000
    g = {r: mem.get(base + 8 * i, 0) for i, r in enumerate(E.INPUT_REGS)}
    fl = x86_flags_cmp(mem.get(0x7f000030, 0), mem.get(0x7f000038, 0))
    buf = bytearray(8192)
    cells, overlap, outside = sorted((a - r14, v) for a, v in mem.items() if 0 <= a - r14 < 8192), False, []
    last = -8
    for off, v in cells:
        if off < last + 8:
            overlap = True
        last = off
        b = struct.pack("<Q", v & ((1 << 64) - 1))
        n = min(8, 8192 - off)
        buf[off:off + n] = b[:n]
    for a in mem:
        if not (0 <= a - r14 < 8192) and not (0x7f000000 <= a < 0x7f000040) and a != 0xf000000:
            outside.append(hex(a - r14))
    return E.Input(g, fl, bytes(buf), src="spectector-cex"), overlap, outside


def cex_check(row):
    """Spectector's counterexample A/B run as x86 on the hardware program."""
    import muasm as MU
    sha = row["program_sha256"]; sid = sha[:16]
    an, oa, ob, prog, mp, ins_rw = AN.analyse(sid)
    txt = open(glob.glob(f"{AN.B}/hw_v1_r6_reread56_*/{sid}.out")[0]).read()
    (ca, cb), win = MU.counterexample(txt)
    progs = H.find_programs({sha})
    att, _ = H.to_att(progs[sha])
    rwm = frewrite(att, markers=True)
    instrs = strip_instrs(rwm.text)
    att_m = E._mark(att)
    to_k = lambda pc: instrs[mp[pc] - 8][1] if mp[pc] >= 8 else None
    kind, _, sink_pc, stackb = an["diff"]["A"]
    ks, kb = to_k(sink_pc), to_k(stackb[0])
    S = Spec(att_m)
    out = {"sid": sid}
    res = []
    for (regs, mem) in (ca, cb):
        inp, ov, outside = spectector_case_to_input(regs, mem)
        a = S.arch(inp)
        sp = S.spec(inp, kb, 10 ** 6)
        sink = [x[2] - E.R14 for x in (sp or {}).get("spec_acc", []) if x[3] == ks]
        allspec = [(x[3], x[2] - E.R14) for x in (sp or {}).get("spec_acc", [])]
        res.append({"arch": a, "reached": (sp or {}).get("reached"), "sink": sink, "spec": allspec,
                    "overlap": ov, "outside": outside})
    A, B = res
    out["arch_equal_x86"] = A["arch"] is not None and B["arch"] is not None and \
        A["arch"][0] == B["arch"][0] and [x[1] for x in A["arch"][1]] == [x[1] for x in B["arch"][1]]
    out["sinkA"] = [hex(x) for x in A["sink"]]; out["sinkB"] = [hex(x) for x in B["sink"]]
    sa, sb = A["sink"][:1], B["sink"][:1]
    out["sink_exact_differs"] = sa != sb
    out["sink_line_differs"] = [x >> 6 for x in sa] != [x >> 6 for x in sb]
    out["sink_set_differs"] = [(x >> 6) & 63 for x in sa] != [(x >> 6) & 63 for x in sb]
    sA = {(x >> 6) & 63 for _, x in A["spec"]}; sB = {(x >> 6) & 63 for _, x in B["spec"]}
    aA = {(x[1] - E.R14 >> 6) & 63 for x in A["arch"][1]} if A["arch"] else set()
    aB = {(x[1] - E.R14 >> 6) & 63 for x in B["arch"][1]} if B["arch"] else set()
    out["hwtrace_differs"] = (sA | aA) != (sB | aB)
    out["mem_overlap"] = A["overlap"] or B["overlap"]
    out["cells_outside_sandbox"] = sorted(set(A["outside"] + B["outside"]))
    out["spectector_sink_addr"] = [an["addrA"], an["addrB"]]
    out["r14"] = [hex(ca[0].get("r14", 0)), hex(cb[0].get("r14", 0))]
    return out


def mutation_search(row, n_base=60, trials=12, seed=1):
    """Is there a same-CT-SEQ-class pair whose wrong-path L1 set bitmap differs?
    Pairs: recorded input x mutation of one input register or one sandbox word.
    Also: can any input (recorded, mutated or generated) take each branch direction?"""
    import random
    rng = random.Random(seed)
    o = json.load(open("/private/tmp/claude-501/s/011713568310/scratchpad/hwcheck_idx.json"))[row["program_sha256"][:16]]
    sha = row["program_sha256"]
    att, _ = H.to_att(H.find_programs({sha})[sha])
    S = Spec(E._mark(att))
    kb, ks = o["branch_ks"][0], o["sink_k"]
    cells = [c for c in H.plan_cells() if c["asm_sha256"] == sha]
    rd = recorded_dir(cells[0])
    rec = [E.load_revizor_input(p) for p in sorted(glob.glob(str(rd / "input_*.bin")))]
    def obs(inp):
        a = S.arch(inp)
        if a is None:
            return None
        sp = S.spec(inp, kb, 10 ** 6)
        if not sp or not sp.get("reached"):
            return (a, None, frozenset(), frozenset())
        sa = sp["spec_acc"]
        return (a, sp["taken"], frozenset(((x[2] - E.R14) >> 6) & 63 for x in sa),
                frozenset(((x[2] - E.R14) >> 6) & 63 for x in sa if x[3] == ks))
    dirs = collections.Counter()
    found_any = found_sink = None
    base = rec[:]
    rng.shuffle(base)
    for inp in base[:n_base]:
        b = obs(inp)
        if b is None or b[1] is None:
            continue
        dirs[b[1]] += 1
        archsets = frozenset(((x - E.R14) >> 6) & 63 for _, x in b[0][1])
        for t in range(trials * 7):
            regs = dict(inp.regs); mem = bytearray(inp.mem)
            which = rng.randrange(7)
            if which < 6:
                r = E.INPUT_REGS[which]
                regs[r] = regs[r] ^ (rng.getrandbits(7) << 6) if rng.random() < 0.7 else rng.getrandbits(64)
            else:
                off = rng.randrange(0, 8192 - 8)
                mem[off:off + 8] = rng.randbytes(8)
            m = E.Input(regs, inp.flags, bytes(mem))
            c = obs(m)
            if c is None or c[1] is None:
                continue
            dirs[c[1]] += 1
            if c[0][0] != b[0][0] or [x[1] for x in c[0][1]] != [x[1] for x in b[0][1]]:
                continue
            if (archsets | c[2]) != (archsets | b[2]) and not found_any:
                found_any = {"mutated": (["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "mem"][which]), "taken": b[1]}
            if c[3] != b[3] and not found_sink:
                found_sink = {"mutated": (["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "mem"][which]), "taken": b[1]}
    gen = E.gen_inputs(600, seed)
    gdirs = collections.Counter()
    for g in gen:
        a = S.arch(g)
        if a is None:
            continue
        sp = S.spec(g, kb, 1)
        if sp and sp.get("reached"):
            gdirs[sp["taken"]] += 1
    return {"sid": sha[:16], "mut_dirs": dict(dirs), "gen_dirs": dict(gdirs),
            "same_class_set_diff_found": found_any, "same_class_sink_set_diff_found": found_sink}


def earliest_exposure(sha, kb_hint=None):
    """Shortest wrong-path distance (original instructions after the branch) at which two
    recorded inputs of one CT-SEQ class touch different L1 sets, for the (only) jcc.
    Returns (n_classes_exposed, min_distance, instruction at that distance, direction counts)."""
    att, _ = H.to_att(H.find_programs({sha})[sha])
    am = E._mark(att)
    orig = strip_instrs(am)
    jccs = [k for s, k in orig if re.match(r"j(?!mp)", s)]
    kb = kb_hint if kb_hint is not None else jccs[0]
    cells = [c for c in H.plan_cells() if c["asm_sha256"] == sha]
    rd = recorded_dir(cells[0])
    rec = [E.load_revizor_input(p) for p in sorted(glob.glob(str(rd / "input_*.bin")))]
    S = Spec(am)
    classes = collections.defaultdict(list)
    dirs = collections.Counter()
    for inp in rec:
        a = S.arch(inp)
        if a is None:
            continue
        sp = S.spec(inp, kb, 10 ** 6)
        key = (tuple(a[0]), tuple(x[1] for x in a[1]))
        arch = frozenset(((x[1] - E.R14) >> 6) & 63 for x in a[1])
        if not sp or not sp.get("reached"):
            classes[key].append((None, arch, {})); continue
        dirs[sp["taken"]] += 1
        per = collections.defaultdict(set)
        for x in sp["spec_acc"]:
            per[x[4]].add(((x[2] - E.R14) >> 6) & 63)
        classes[key].append((sp["taken"], arch, per))
    minority = None
    if dirs:
        minority = min(dirs, key=lambda d: dirs[d]) if len(dirs) == 2 else None
    n, best = 0, None
    n_min = 0
    for v in classes.values():
        if len(v) < 2:
            continue
        # cumulative footprint up to distance d
        dmax = max([max(p, default=0) for _, _, p in v] + [0])
        for d in range(1, dmax + 1):
            fp = {frozenset(arch | set().union(*[s for k, s in p.items() if k <= d])) for _, arch, p in v}
            if len(fp) > 1:
                n += 1
                if v[0][0] == minority:
                    n_min += 1
                best = d if best is None else min(best, d)
                break
    ins_at = None
    return {"jcc_count": len(jccs), "exposed_classes": n, "exposed_minority_dir": n_min,
            "min_exposing_distance": best, "dirs": {str(k): c for k, c in dirs.items()}}
