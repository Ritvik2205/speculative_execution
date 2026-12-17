# Spectector coverage plan for the V1 hardware programs

Date 2026-12-17. Planning and measurement only. Nothing here ran Spectector, hardware or any third-party code; the census uses llvm-mc (already in the translation layer) and the round 3 parser listings that are already on disk.

Scope: the 664 programs behind the hardware-labelled V1 pairs (`eval/pairs/data/pairs_hw.jsonl`, `eval/pairs/data/pool2/pairs_hw_pool2.jsonl`, 1,582 pair sides + 3 Revizor controls), as run in PHT round 3 (`oracle/audit/inputs/hw_spectector_r3.jsonl`). Round 3 judged 14 (9 model_leak, 5 safe) and abstained on 650.

Files:

| file | what |
|---|---|
| `census.py` | the census (`python3 -m oracle.translate.coverage_plan.census`; ~25 min the first time because of llvm-mc, then cached in `.cache_texts.json`, which is not committed) |
| `census.jsonl` | one row per program: r3 verdict and reasons, every blocker, the rejected instructions |
| `census.json` | counts per blocker, sole-blocker counts, greedy cumulative coverage, tier scenarios with pair sides |

## 1. Census: why 650 programs are not judged

**Method.** Each program is rebuilt the way `oracle/audit/hw_spectector.py` builds it (plan cell, then `program.asm` by sha256, then Intel to AT&T with identical bytes, then `gas.normalize`). Blockers come from two sources:

- **Static losses** from the translation layer, for all 664 programs. These are the condition codes Spectector's table lacks.
- **Parser rejections.**
  - For the 243 programs that passed the static check: every `unsupported_ins(...)` line Spectector's own parser printed in round 3 (`oracle/build/translate/hw_v1_r3_r1_*/<sha16>.out`). The parser lists every unsupported line in the text, not only the first one executed.
  - For the other 421, which were never parsed: inferred from a table learnt on those 243. No (prefix, mnemonic) was seen as both accepted and rejected, so the table has no ambiguous entries.
  - Four bodies were never parsed at all: `idiv` and `cwtl`, classed unsupported from the translator table (`docs/research/2026-11-18-verifier-internals.md`, branch `research/verifier-internals`); `decw` and `movzbq`, classed supported by the suffix-stripping rule that already accepts `decb` and `movzbl`.
  - Check of the table: every one of the 14 programs it calls blocker-free was judged in round 3, and every judged program is blocker-free.

The round 3 reasons field keeps only the first reason, so it under-counts. For example, 218 programs show only "path 0: 1 unsupported instruction(s)", and 54 show only `cmovnoq`. The census lists all blockers.

**Programs carrying each blocker** (a program usually carries several: median 3, maximum 6; only 86 have exactly one):

| blocker (fix unit) | programs | sole blocker |
|---|---|---|
| `lock` prefix (on add/adc/sub/sbb/and/or/xor/inc/dec/neg/not/bt*) | 539 | 32 |
| `bt`/`bts`/`btr`/`btc` | 439 | 12 |
| `cmovo`/`cmovno` | 186 | 8 |
| `div`/`idiv` | 131 | 11 |
| `bsf`/`bsr` | 130 | 0 |
| `cmovp`/`cmovnp` | 121 | 17 |
| `seto`/`setno` | 81 | 0 |
| `sets`/`setns` | 72 | 0 |
| `cwtd`/`cwtl` | 56 | 0 |
| `setp`/`setnp` | 50 | 6 |
| `jp`/`jnp` (only `jnp` is unsupported) | 44 | 0 |
| `bswap` | 32 | 0 |
| `jo`/`jno` | 32 | 0 |
| `loop`/`loopne` | 14 | 0 |
| `jrcxz` | 11 | 0 |

**Cumulative blocker-free programs, fixing in greedy order of yield** (start: 14):

lock 46 → bt* 158 → bsf/bsr 207 → cmovo/no 264 → cmovp/np 318 → div/idiv 370 → seto/no 416 → sets/ns 464 → cwtd/cwtl 508 → setp/np 543 → jnp 579 → jo/jno 611 → bswap 639 → loop 653 → jrcxz 664.

**The same fixes grouped by tier** (section 2), cumulative. Pair sides are out of 1,582.

| tier | programs blocker-free | pair sides |
|---|---|---|
| now | 14 | (as round 3) |
| A0: drop `lock` | 46 | 117 |
| + A1: exact straight-line rewrites (bt*, bsf/bsr, bswap, sets/setns, cwtd/cwtl, jnp) | 265 | 656 |
| + A2: div/idiv | 292 | 717 |
| + B: flag-model approximations (o/no, p/np in cmov/set, jo/jno) | 639 | 1,544 |
| + C: loop/loopne, jrcxz | 664 | 1,582 |

Blocker-free is an upper bound on "judged". Timeouts, unknown solver results and step-budget warnings can still cause an abstain. So far all 14 blocker-free programs were judged, and no program was killed at 300 s.

`lock` is the gate. It sits in 81% of programs, so no other single fix moves coverage much until `lock` is handled. Fixing `lock` alone only reaches 46.

## 2. Rewrites, their fidelity risk, and how to gate them

Today's fidelity rule is identical `.text` bytes. Every rewrite below breaks that rule by design. Each needs its own named, versioned rule, in the same way the prologue got `revizor-inputs@1`. Each verdict must then record which rewrites it rests on, so agreement can be stratified by rewrite.

Three facts shape the risk:

- **What Spectector observes.** It sees the pc, load/store addresses and speculative branch outcomes, and it always mispredicts conditional branches. A rewrite that keeps every memory address and adds no conditional branch can only change architectural values. It changes a verdict only through which values reach an address.
- **No-op padding.** The Revizor programs never use `r8`–`r13` or `r15`, so those are free scratch registers. Spills to constant addresses outside the sandbox (as the prologue does) add the same observation in both runs, so they are invisible to SNI.
- **Window inflation.** The window is counted in µAsm steps (default 200). Programs are about 33 instructions, roughly 100–130 steps. Multi-instruction expansions consume window, which can turn a real leak into a false safe. Every expansion must be counted per program, and a program must abstain if the expanded speculative path would exceed `-w`. Alternatively, raise `-w` by the inserted steps; that needs a prereg amendment.

| fix | rewrite | what it changes | risk to the verdict |
|---|---|---|---|
| **A0 `lock`** | Drop the `F0` prefix. Fidelity rule: bytes identical after removing `F0` prefixes. | Nothing architectural on one thread, since atomicity only matters with another agent. Spectector already treats the body correctly. | **Low for the model, not zero against hardware.** Locked RMWs order memory like `mfence` on Intel, and later loads may be held back or machine-cleared. Hardware may therefore leak less than Spectector predicts after a `lock`, the same kind of window difference as the `shifted` disagreements. Pre-register "Spectector leak, Revizor safe, `lock` between branch and transmit" as a known boundary category, and report agreement with and without lock-bearing programs. Do not map `lock` to `mfence`: Spectector turns that into `spbarr`, a full speculation barrier, which a locked op is not. |
| **A1 `bt*`** | Value: `tmp = (dst >> (off mod w)) & 1`; bts/btr/btc OR/AND-NOT/XOR the bit back. CF: put `c1,c2` in a state where `b` is true iff the bit is set (e.g. `xor $1,tmp; cmp $1,tmp`). **Register-offset memory forms (180 programs) address `base + (off >>s log2 w) * (w/8)`.** The rewrite must compute exactly that address, then load, modify and store. | Architectural values. Memory addresses are kept only if the bit-string address is reproduced. | **Medium.** (1) Getting the register-offset address wrong changes an observation, which directly flips verdicts. This is the riskiest bt form. (2) `bt` leaves ZF unchanged and other flags undefined, but the `cmp` emulation overwrites Spectector's whole `c1,c2`. A later `je`/`js` reading pre-`bt` flags would see different values. Abstain on programs where a non-CF flag is read after a `bt*` before the next flag write. |
| **A1 `bsf`/`bsr`** | Branchless: `bsf = popcnt((x & -x) - 1)` (SWAR popcount from shifts, ands, adds and a multiply). `bsr` = smear right, then popcount, then 1. ZF: `cmp $0, x`. When `x = 0`, keep `dst` (as Intel/AMD do) via `cmov`. | Values only, no branch. | **Low-medium.** Exact values, but about 20 µAsm steps each, so this is the main source of window inflation. |
| **A1 `bswap`** | Shift/and/or sequence; flags untouched. | Values only. | **Low.** About 15 steps. |
| **A1 `sets`/`setns`** | `mov $0,dst8; mov $1,%r15; cmovs %r15,dst` (`cmovs` is in Spectector's table). | None under Spectector's model, which already writes byte registers at full width. | **Low.** |
| **A1 `cwtd`/`cwtl`** | `cwtd`: `dx = ax >>s 15`; `cwtl`: `movswl %ax,%eax` (`movs` is parsed). | Values only. | **Low.** Spectector's `movs` does no real sign extension, a pre-existing approximation. |
| **A1 `jnp L`** | `jp .Lskip; jmp L; .Lskip:` | Nothing. It is still one conditional branch on the same (already approximated) parity relation, and direct `jmp` is never speculated. | **Low.** Exact in µAsm. |
| **A2 `div`/`idiv`** | Exact only if muAsm has `/` and `mod` operators. Check the translator source first. Otherwise there is no exact rewrite. A divide by zero is a fault, which Revizor programs avoid by construction. | Values only. | **Unknown until the operator check.** If the operators are missing, A2 moves to B ("taint-preserving"). |
| **B overflow/parity in `cmov`/`set`, `jo`/`jno`** | Spectector's flag model is just `c1,c2` (the last compare). Overflow and parity cannot be written in it, so no exact rewrite exists. Substitute a modelled condition over the same `c1,c2` (e.g. `cmovo`→`cmovl`, `cmovnp`→`cmovne`, `jo`→`jl`). | Architectural values (which side a `cmov`/`set` takes), and for `jo`/`jno` the architectural direction of a branch. Taint is preserved: the result still depends on the same flag inputs and operands. | **Medium-high.** SNI is relational, so taint-equal programs usually get the same verdict. But path feasibility and address values change. `jo`/`jno` also change which architectural paths exist. Spectector already approximates `jp` and arithmetic flags the same way, so this is the existing approximation applied more widely, not a new kind. Report B-dependent verdicts as their own stratum, never pooled silently. |
| **C `loop`/`loopne`, `jrcxz`** | Decrement without touching flags (`lea -1(%rcx),%rcx`), then branch. `loopne` becomes **two** conditional branches (rcx and ZF). | Adds a speculation source the hardware does not have: Spectector mispredicts each branch separately. | **High.** This can create leaks that do not exist on hardware. Leave these 25 programs abstaining. They are only 11 programs and 38 pair sides beyond B. |

**Probe gate** (pattern: `oracle/translate/probes/revizor_inputs/`, `expected.json`, run before any program, all "with" verdicts must match). Each rewrite rule gets a probe directory with three checks:

1. **Architectural equivalence** (Mac, Unicorn, our own code):
   - Run the original and the rewritten program on N≥1000 Revizor-style random inputs: the 6 input registers, flags and the 8 KB sandbox.
   - Require equal final registers (scratch excluded), memory and flags read later.
   - Require the same sequence of sandbox load/store addresses, ignoring the rewrite's own constant-address scratch accesses.
   - This proves A0 and A1. For B it must be reported as a measured mismatch rate, not a pass.
2. **Verdict probes** (Spectector, same image, with the `revizor-inputs@1` prologue). For each rule:
   - the rewritten instruction feeding a load address under a mispredicted branch: expect leak;
   - the same with `lfence`: expect safe;
   - the instruction off the transmit path: expect safe.
   - For `bt` with a register offset, add a probe where only the bit-string address carries the secret: expect leak.
   - For `lock`, add a probe with the locked RMW between branch and transmit: the expected verdict is leak for Spectector, recorded as a model/hardware difference.
3. **Window accounting**: the inserted µAsm steps on the longest speculative path, logged per program. The program abstains if a transmit falls beyond `-w` after expansion but not before.

## 3. A second voter for these programs: did anything change?

- **Planted-pointer front end** (ticket 46, closed 2026-12-17). The load gate PASSED. The store gate FAILED with SMT off (diagnostic: 0/200 with SMT off, 199/200 with SMT on). But its lift (`oracle/harness/pointer/lift.py`) is built for the tainted-victim template: an `sz` gate raised to run the mispredicted side, a victim index in `rdi`, and `arr` at fixed archleak addresses. **It has never been applied to a Revizor program** (round 4: harness/revizor co-adjudicated n = 0). Revizor programs have none of that structure: their speculation comes from random flags and registers, and every address is masked into the 8 KB `r14` sandbox. This is the same mismatch that sank the Revizor adapter (ticket 37: fire rate 2–4%, one original at 0/3500; vote withdrawn, prereg 2026-12-05 second). Two lessons do carry over: the zero-page aliasing fix (write every world page) and per-kind gating. A Revizor-specific lift would mean planting into sandbox words, with an alphabet confined to the sandbox's 128 lines (about 6 bits). Nothing has changed the low hardware fire rate that failed the adapter. **Verdict: no change; not a credible voter for these 664 without a new adapter and a new i5 gate.**
- **Pitchfork** (ticket 32). It models x86-64 PHT on binaries through angr/VEX, which lifts `lock`, `bt*`, `bsf`, `bswap`, `div` and every flag condition natively, so it would need **none** of the rewrites. Caveats:
  - It is only tractable at a window of about 20 instructions.
  - It needs a 2019 angr fork and has no "unknown" verdict.
  - It is third-party code, so it needs the owner's go-ahead before it is built or run.
  - It shares Haunted's contract, which does not matter here because Haunted cannot vote (32-bit only).

  It is the only candidate that is independent of Spectector's translator.
- **Speculative emulator.** Not a voter: it found 0 leaks in all 806 hardware labels and is not validated on masked addresses (memory note).

## 4. Recommended next step

1. **Do A0 + A1 together, gated, under one prereg amendment.**
   - Work: a `rewrite.py` beside `gas.py` with a versioned rule set (`hw-rewrites@1`), the Unicorn equivalence check, the per-rule probes, and window accounting.
   - Expected coverage: **14 → up to 265 programs (40%), 656 of 1,582 pair sides (41%)**, minus any window abstains. Only lock-free programs (about 19%) can be judged without the `lock` drop, so A0 must come first and its hardware-boundary category must be pre-registered.
   - Cost: Mac-only, about 2–3 days. One Spectector batch on 265 programs at 300 s fits the round 3 runner unchanged.
2. **Check muAsm division** (translator source, read only) before deciding whether A2 is exact (+27 programs, +61 sides).
3. **Treat B as a separate decision.** It would take coverage to 639 programs (96%, 1,544 sides), but only as a "taint-preserving approximation" stratum. Run it only if the A0+A1 stratum agrees with Revizor at least as well as round 3 did (≥ 83%). Report it apart from the exact stratum.
4. **Ask the owner about Pitchfork** as an independent PHT voter on the same programs. It is the only path to a second voter that does not inherit Spectector's translator or flag model.
