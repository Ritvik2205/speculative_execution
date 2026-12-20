import json, collections
SP = "/private/tmp/claude-501/s/011713568310/scratchpad/"
ROOT = "/Users/ritvikgupta/SpecExec/"
rows = [json.loads(l) for l in open(ROOT + "oracle/audit/results/pht_round6/disagreements.jsonl")]
facts = json.load(open(SP + "facts.json"))
hc = json.load(open(SP + "hwcheck_idx.json"))
cex = {o["sid"]: o for o in json.load(open(SP + "cex.json"))}
mut = {o["sid"]: o for o in json.load(open(SP + "mut.json"))}
expo = json.load(open(SP + "expo.json"))
sib = json.load(open(SP + "siblings.json"))
rer = json.load(open(SP + "rerun_results.json"))

FENCE_BR = "A-fence: lfence directly before the mispredicted jcc (known difference, prereg amendments 2026-12-13 / 2026-12-18 second, item 8)"
FENCE_COND = "A-fence (generalised): every load feeding the branch condition is behind an lfence, so the jcc resolves on dispatch; Spectector's window ignores resolution time"
LATENCY = "A-latency: the deleted instruction was what delayed branch resolution; Spectector's fixed 200-step window does not depend on resolution latency"
LOCK_TX = "A-lock: the transmit is a locked read-modify-write fed by a wrong-path load (dropped-lock known difference, prereg 2026-12-18 item 7)"
INPUTS = "B-inputs: a same-class input pair with a different L1-set footprint exists on x86, but none is among Revizor's recorded inputs (which were generated for the unmodified program)"
RARE_DIR = "B-direction: the input direction needed to mistrain the branch is practically never produced by Revizor's input generator"
DEAD = "C-dead-edge: the branch condition is constant for every input (SF of an `and $8191` is always 0); Spectector always mispredicts, Revizor's in-place training can never reach the other edge (only cross-branch PHT training could)"
UNK = "D: no mechanism identified"

manual = {
 # cf_nonleak: lfences inserted before non-essential ops end up fencing the branch condition
 "662b5b903c30ec3e": ("a", FENCE_COND, "medium", "jl reads cmpb %dl,%bl; dl comes from cmovleq (%r14,%rdx) which sits before the first inserted lfence, bl is register-only; so the condition is complete before the jcc dispatches."),
 "6b0dc1c77e100051": ("a", FENCE_COND, "medium", "jne reads ZF from sbbq $-122,(%r14,%rsi) (bt*/setcc in between leave ZF alone); an inserted lfence follows sbbq, so the condition is complete before the jcc dispatches."),
 "dc54c782f960733a": ("a", FENCE_COND, "medium", "jl reads addb $-95,%bl; bl comes from cmovaeq (%r14,%rax),%rbx, which is before the second inserted lfence; only register ops between that lfence and the jcc feed the condition."),
 # entry: no mechanism
 "177a05e4c5e4f9e4": ("d", UNK, "low", "Only change from the 10/10-violating v1_fallthrough sibling is one lfence at program start, which fences none of the loads feeding jg (cmpb (%r14,%rax),%cl is after it) and changes no contract class (recorded-input exposure identical: 59 classes, earliest at wrong-path distance 6). Revizor 0/10 here, tail sibling flaky: the hardware leak is timing-marginal; cannot tell whether the entry fence removes it or the replay stopped triggering. A locked RMW (lock xorl) sits between branch and Spectector's transmit, but the violating sibling has the same lock."),
 "3f02eec38e6835d8": ("d", UNK, "low", "No 10/10-violating sibling in this group (tail flaky, shifted safe). Spectector's first difference is inside one cache line (btsl bit-string address 0x1204 vs 0x1200, the bit offset is ebx&7); the only L1-set difference the recorded inputs expose is 14 instructions into the wrong path. Cannot tell between a too-short hardware window (a) and a sub-line-only leak at the transmit (c)."),
 "529a2fcb7e467292": ("d", UNK, "low", "Only change from the 10/10-violating v1_fallthrough sibling is one lfence at program start; js reads addw %dx,(%r14,%rdi), which is after that fence, so the condition is not fenced. Recorded-input exposure identical to the sibling (48 classes, earliest distance 6). Tail sibling flaky: timing-marginal leak or replay flake, cannot tell."),
 # cf_nofence_ess
 "01e9e36e8365461b": ("b", INPUTS, "medium", "Deleted instruction was the sibling's transmit (movswq (%r14,%rdi), wrong-path distance 5). Remaining transmit xorq %rsi,(%r14,%rcx) at distance 3; rcx is only used as data architecturally, so it is free within a CT-SEQ class. Mutating rcx bits 6-12 of a recorded input gives a same-class pair with a different L1 set; none of the 200 recorded inputs forms such a pair (0 exposing classes; only 12/200 inputs take the direction that mispredicts into the wrong path)."),
 "035f1d0f68786762": ("b", INPUTS, "low", "Deleted the sibling's transmit (mulw (%r14,%rsi), distance 3). The branch condition is register-only (cmpb %sil,%dil), so the hardware window is short. Remaining early transmit sbbb $-58,(%r14,%rbx) (distance ~3-4) differs at L1-set level when rax is mutated (btsq %rax,%rbx), but no recorded class varies it; recorded inputs expose differences only at distance 10, plausibly beyond the window. Mixed (b)+(a); (b) chosen because a near transmit with a real set-level leak exists."),
 "2d8d6add39726b7d": ("b", INPUTS, "medium", "Deleted the sibling's transmit (movzbl (%r14,%rdi), distance 2). Spectector's own counterexample is valid under x86 (same contract trace) and differs at L1-set level at adcw %bx,(%r14,%rax) (0x843 vs 0x8a4): rax carries a byte loaded architecturally (subb (%r14,%rax),%al), whose value is not in the contract. No recorded class exposes it (0 classes)."),
 "32fd82833ac56548": ("a", LOCK_TX, "low", "Deleted the sibling's transmit (mulw (%r14,%rcx), distance 4). Remaining transmit is lock xorb %dl,(%r14,%rcx) at distance 8, its address loaded on the wrong path by cmovbel (%r14,%rsi). Recorded inputs expose exactly 1 class (the only 2 inputs that take the mispredicted direction, 2/200) — the same single class that let Revizor catch the sibling — so inputs are not the gap; a locked RMW after a dependent wrong-path load is likely not executed speculatively. Could also be (b)-thin inputs."),
 "4c09e0624ea2a3e8": ("b", INPUTS, "medium", "Deleted the sibling's transmit (imull (%r14,%rsi), distance 3). Remaining transmit orw $32768,(%r14,%rbx) at distance ~4; rbx is not an address architecturally, and mutating its bits 6-12 gives a same-class L1-set difference; 0 recorded classes expose it (sibling: 25)."),
 "7a3941de71c4e8cd": ("d", UNK, "low", "Recorded inputs expose 45 classes from distance 2 in this program, as many as in the 10/10-violating sibling (48, distance 2), yet Revizor is 0/10. The deleted instruction (andw %dx,(%r14,%rdi), distance 5) matters on the i5 in a way a cache-footprint model of the wrong path does not capture. A locked RMW (lock orw) precedes Spectector's transmit; dropped lock (a) is possible but not shown."),
 "c5771ac257a0ba3b": ("a", LOCK_TX, "low", "Deleted the sibling's transmit (subb (%r14,%rsi),%cl, distance 3). Remaining transmit lock adcl $53,(%r14,%rcx) at distance 9, rcx from a wrong-path cmovaw load; recorded inputs expose the same single class as the violating sibling, so inputs are not the gap; a locked RMW after a dependent wrong-path load is likely not executed speculatively."),
 "d0a8e77e66da7d63": ("d", UNK, "low", "Recorded inputs expose 50 classes from distance 3, identical to the 10/10-violating entry sibling, yet Revizor is 0/10 after deleting a wrong-path store (movb %al,(%r14,%rsi), ~9 instructions in). A locked RMW (lock sbbq) sits between branch and Spectector's transmit. Like 7a3941de: the hardware leak depends on the deleted store in a way the model does not explain."),
 "e6d68cc2941a14fe": ("a", LATENCY, "medium", "Deleted instruction is a locked RMW before the branch (lock subw $1,(%r14,%rcx)); jb reads CF from btsl $5,(%r14,%rbx), whose load can no longer be held behind the lock, so the branch resolves earlier. Wrong path and recorded-input exposure are unchanged from the 10/10-violating sibling (56 vs 55 classes, earliest distance 5), so inputs are not the gap; the window shrank."),
 "e8624cd094a6172e": ("b", INPUTS, "low", "Deleted the sibling's transmit (andq (%r14,%rdx),%rax, distance 4). Remaining transmits lock subb $-4,(%r14,%rax) (rax free, data-only architecturally) and later movswq (%r14,%rbx); mutating rax gives a same-class L1-set difference, 0 recorded classes expose one (sibling: 55). The transmit is a locked RMW, so (a)-lock is also possible."),
 "efd8fc556e7efd31": ("b", RARE_DIR, "medium", "Deleted the flag producer of jg (lock subb $-120,(%r14,%rsi)); jg now reads andq $8184,%rsi, not-taken only when rsi&8184 == 0. All 200 recorded inputs (and 5099/5100 mutations) take it, so the predictor is never trained so that a not-taken input mispredicts into bb_0_1 where the transmit cmovgq (%r14,%rax),%rcx is (rax loaded from memory on that path). Generated small-value inputs take the other direction (105/600), so the leak is reachable with other inputs."),
 "f72ab816e70896ae": ("c", DEAD, "high", "Deleted the flag producer of js (adcw (%r14,%rax),%si); js now reads SF of andq $8191,%rax, always 0. Never taken in 200 recorded, 5,100 mutated and 600 generated inputs. Spectector mispredicts into the dead taken edge (lock addq %rcx,(%r14,%rbx), rbx free)."),
 "fabdc3ee355f29bf": ("c", DEAD, "high", "Deleted the flag producer of js (addw %dx,(%r14,%rdi)); js now reads SF of andq $8191,%rdi, always 0. Never taken in 200 recorded, 5,100 mutated and 600 generated inputs. Spectector mispredicts into the dead taken edge (sbbb %bl,(%r14,%rax), rax free)."),
}

def short_diff(d):
    d = [x for x in d if not x.startswith("mem[") or "None" not in x][:4]
    return ", ".join(d) if d else "only sandbox cells"

out = []
cnt = collections.Counter()
for r in rows:
    sid = r["program_sha256"][:16]; v = r["variants"][0]
    f, h, c, m, e = facts[sid], hc[sid], cex[sid], mut[sid], expo[sid]
    s = sib[sid]
    sibtxt = "; ".join(f"{k} {a}" for k, (a, b, _) in s.items() if k != v and a) or "none"
    viol = [k for k, (a, b, _) in s.items() if k != v and a == "model_leak"]
    path = (f"mispredicted `{f['branch']}` into .Lbb_0_1; transmit `{f['sink']}` ({f['dist']} instructions into the wrong path"
            + (f", after `{f['locks_between'][0]}`" if f["locks_between"] else "") + ")"
            + f"; Spectector's counterexample differs in {short_diff(f['cex_diff'])}")
    me = e["me"]
    ev = [f"re-run (same image, prologue, rewrites, 300 s): {rer[r['program_sha256']]['verdict']} (model leak reproduced)",
          f"replay of the counterexample under Spectector's semantics: first differing observation is the {h['kind']} of that instruction (rewritten: `{f['rw_sink']}`), addresses {h['spectector_addr'][0]} vs {h['spectector_addr'][1]}",
          ("counterexample is a valid same-class pair under x86 (Unicorn): " + ("transmit L1 set differs" if c.get("sink_set_differs") else "transmit in a different line of the same L1 set" if c.get("sink_line_differs") else "transmit differs only inside one cache line" if c.get("sink_exact_differs") else "transmit address equal under x86 (Spectector's difference comes from its own modelling)"))
          if c.get("arch_equal_x86") else "counterexample is NOT a same-class pair under x86 (Spectector's model diverges on the architectural path: word-sized memory cells / operand-width flags); not used",
          f"Revizor's 200 recorded inputs, branch forced to mispredict in Unicorn: directions {me['dirs']}; {me['exposed_classes']} CT-SEQ classes with a different L1-set footprint, earliest at wrong-path distance {me['min_exposing_distance']}",
          f"mutation search (recorded input x one register/word): same-class set-level difference {'found via ' + m['same_class_set_diff_found']['mutated'] if m.get('same_class_set_diff_found') else 'not found'}",
          f"siblings of the same violation, Revizor round 6: {sibtxt}"]
    if e.get("ref") and isinstance(e["ref"][1], dict):
        ev.append(f"violating sibling {e['ref'][0]}: {e['ref'][1]['exposed_classes']} exposing classes, earliest distance {e['ref'][1]['min_exposing_distance']}")
    if v == "shifted":
        cat, fam = "a", FENCE_BR
        conf = "high" if viol else "medium"
        note = ("lfence directly before the jcc: the jcc and the wrong path dispatch only after every older load has completed, so the misprediction resolves within a few cycles. "
                "The lfence changes no contract trace, so the input classes and the exposure are identical to the siblings" +
                (f" ({', '.join(viol)} violate 10/10 on the same inputs)" if viol else " (no 10/10-violating sibling in this group, only flaky ones)") + ".")
    else:
        cat, fam, conf, note = manual[sid]
    ev.append(note)
    cnt[(cat, v == "shifted")] += 1
    out.append({"program_sha256": r["program_sha256"], "group": r["group"], "variants": r["variants"],
                "category": cat, "family": fam,
                "leaking_path": path, "evidence": ev, "confidence": conf,
                "spectector_rerun": rer[r["program_sha256"]]["verdict"],
                "post_hoc": True, "read_by": "agent (Claude), 2026-12-20; not reviewed by a person"})
with open(ROOT + "oracle/audit/results/pht_round6/disagreements_read.jsonl", "w") as fh:
    for o in out:
        fh.write(json.dumps(o) + "\n")
print(cnt)
print(collections.Counter(o["category"] for o in out), collections.Counter((o["category"], o["confidence"]) for o in out))
print(collections.Counter((o["variants"][0], o["category"]) for o in out))
