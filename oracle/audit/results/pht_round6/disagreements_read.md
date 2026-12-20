# Round 6 PHT disagreements, read one by one (ticket 56)

**This is a post hoc analysis.** It changes no label and no frozen file. It was read by an agent (Claude) on 2026-12-20 and has not been reviewed by a person. Per-program rows: `disagreements_read.jsonl` (same directory).

Scope: the 50 programs in `disagreements.jsonl`. Each is a V1 hardware program where Spectector (round 6: `hw-rewrites@1+hw-flags@1`, prologue `revizor-inputs@1`, pinned image, 300 s) says model leak and Revizor says safe (0 of 10 replays).

Categories, fixed in the ticket before reading:

- (a) Spectector over-approximation
- (b) Revizor miss
- (c) contract difference
- (d) cannot tell

## Method

1. **Re-run.** Each program was rebuilt through the round 6 code path (`oracle.audit.hw_spectector`: `to_att` → `flags.rewrite` → `prologue()` → `run_once(..., per_program=True)`, 300 s). This happened locally in Docker, as batch `oracle/build/translate/hw_v1_r6_reread56_*`.
   - The input text matches the round 6 text byte for byte on all 50 programs.
   - **All 50 reproduce `leak`, so none falls to (d) for want of a reproduction.** This was one re-run, not two.
2. **Leaking path.** I replayed Spectector's printed counterexample (Case A and Case B) concretely under muAsm semantics.
   - The replay is a small interpreter that copies `muasm_semantics.pl`: always mispredict, nested speculation, window 200, `spbarr` zeroes the window.
   - It finds the first speculative observation that differs, and the branch it speculates under.
   - Each muAsm step is mapped back to its hardware instruction. The mapping comes from translating marker-interleaved copies of the program, plus the `__rw_k` markers that `flags.rewrite(markers=True)` emits.
   - The replay found a differing observation on all 50. Every program has exactly one `jcc`, and every leak is a load or RMW on the taken path (`.Lbb_0_1`) when that branch goes architecturally not-taken.
3. **Is it real on x86, and could Revizor's inputs show it?** I ran the hardware program (Revizor's text, as on the i5) in Unicorn with the repo's harness (`oracle/translate/rewrite_equiv.py`), on the violation's 200 recorded `input_*.bin`.
   - Input classes are formed by the CT-SEQ trace: pc plus load/store addresses, as in the config `loads+stores+pc`, `no_speculation`.
   - Then I forced the misprediction of that branch, ran the wrong path until an `lfence` or the end, and compared the L1-set footprints of class members (`(offset >> 6) & 63`, the Prime+Probe view).
   - The same was done on each group's sibling that violates on hardware (variants of the same violation, same inputs).
   - I also ran three supporting checks:
     - Spectector's counterexample run as x86;
     - a mutation search (recorded input × one register or 8-byte word, kept if the CT-SEQ trace is unchanged);
     - branch direction on 600 generated inputs.
4. **Hardware context.** Revizor round 6 verdicts on every sibling variant of the same violation (`matrix.jsonl`).

The Unicorn model has no timing, no lock semantics and no predictor. It can say whether Revizor's inputs *could* expose a wrong-path difference. It cannot say whether the i5 *does* execute that path.

## Counts

| category | all | `shifted` | others |
|---|---|---|---|
| (a) Spectector over-approximation | 37 | 31 | 6 |
| (b) Revizor miss | 6 | 0 | 6 |
| (c) contract difference | 2 | 0 | 2 |
| (d) cannot tell | 5 | 0 | 5 |
| total | 50 | 31 | 19 |

By variant:

| variant | n | a | b | c | d |
|---|---|---|---|---|---|
| shifted | 31 | 31 | 0 | 0 | 0 |
| cf_nofence_ess | 13 | 3 | 6 | 2 | 2 |
| cf_nonleak | 3 | 3 | 0 | 0 | 0 |
| entry | 3 | 0 | 0 | 0 | 3 |

Confidence:

- (a): 30 high, 5 medium, 2 low.
- (b): 4 medium, 2 low.
- (c): 2 high.
- (d): 5 low.

## Families

**A-fence: `lfence` directly before the mispredicted `jcc`** (31 programs, every `shifted` row). This is a known difference, already listed as a category in the round 3 and round 6 amendments.

- On the i5, the `jcc` and the wrong path dispatch only after every older load completes, so the misprediction resolves within a few cycles.
- Spectector's `spbarr` only stops speculation that is already running. A new speculation starts at the next branch with the full 200-step window.

**A-fence, generalised: the branch condition is fenced** (3 programs, all `cf_nonleak`). This is not in the catalogue as such. The fence is not next to the `jcc`, but every load that feeds the condition sits behind an inserted `lfence`.

Minimal example (from `6b0dc1c7…`):

```
sbbq  $-122, (%r14,%rsi)   # writes ZF
lfence
lock btsw $0, (%r14,%rdx)  # bt*: ZF unchanged
btrq  $132, %rbx           # ZF unchanged
jne   .Lbb_0_1             # resolves at dispatch on hardware
.Lbb_0_1: … movswq (%r14,%rdi), %rbx   # Spectector: leak; i5: 0/10
```

**A-latency: a deleted instruction was what made the branch slow** (1 program, `e6d68cc2`).

- The variant drops a locked RMW before the branch. The wrong path and the recorded-input exposure are unchanged from the sibling that violates 10/10, yet the variant is safe.
- Spectector's window does not depend on how long the condition takes to resolve. The two A-fence families above are special cases of the same gap.

**A-lock: the transmit is a locked RMW whose address comes from a wrong-path load** (2 programs, `32fd8283` and `c5771ac2`, low confidence). This falls under the known "dropped `lock`" difference.

**B: Revizor's recorded inputs cannot show a leak the program has** (6 programs, all `cf_nofence_ess`).

- **B-inputs** (5 programs). Deleting the instruction the minimiser marked essential leaves another transmit. Its address register is free inside a CT-SEQ class (a mutation, or Spectector's own counterexample run as x86, gives a same-class pair with a different L1 set), but no pair among the 200 recorded inputs varies it. The recorded inputs were generated for the unmodified program. This is the risk `02-revizor-internals.md` names for deletion variants.
- **B-direction** (1 program, `efd8fc55`). The other branch direction needs `rsi & 8184 == 0`. It occurs in 0 of 200 recorded inputs but in 105 of 600 generated ones.

**New family, C-dead-edge: Spectector speculates into a branch edge that no input takes** (2 programs, `f72ab816` and `fabdc3ee`). Deleting the flag producer leaves `js` reading SF from `andq $8191, %reg`, which is always 0. The branch is never taken in 200 recorded, 5,100 mutated or 600 generated inputs.

- Spectector's always-mispredict model calls the taken edge a leak.
- Revizor trains the predictor in place, so it can never open that edge. Only cross-branch PHT training could.
- Both tools are right under their own model.

Minimal example (from `f72ab816…`):

```
andq $8191, %rax      # SF := 0 always
js   .Lbb_0_1         # never taken
jmp  .Lexit_0
.Lbb_0_1: … lock addq %rcx, (%r14,%rbx)   # Spectector: leak (rbx is free)
```

**D: unexplained** (5 programs).

- **3 `entry` rows.** The `lfence` sits at program start and fences no condition load. In 2 of the 3 groups a sibling with an identical recorded-input exposure violates 10/10. The tail siblings are flaky, so the leak looks timing-marginal.
- **2 `cf_nofence_ess` rows (`7a3941de`, `d0a8e77e`).** Revizor's inputs expose the same wrong-path difference as in the violating sibling, yet the deletion of a *later* wrong-path RMW or store makes the variant safe. A cache-footprint model cannot explain this. Both have a locked RMW before Spectector's transmit.

**Findings that do not drive a category but matter for the voter:**

- **Spectector observes exact byte addresses.** Its printed counterexample differed only inside one cache line on 27 of 50 programs, and at L1-set level on only 12.
  - The verdicts still stand, because line-level same-class pairs exist (recorded inputs or mutation) for every (a) row.
  - On `3f02eec3`/`63831f8e` the transmit itself (`btsl %ebx, (%r14,%rax)`, bit offset `ebx & 7`) can only ever differ inside a line.
  - This granularity difference is a contract difference that the current voting rule does not use.
- **The printed counterexample is not always valid as x86.** On 7 of 50 programs the two configurations do not even have the same architectural trace under x86. On another 4 they do, but the transmit addresses are equal.
  - Traced examples:
    - `4ad8d4f7`: `testb $-36, %dl` is computed at 64 bits. This is the operand-width fault that hw-flags@1 leaves open (ticket 50).
    - `01756d9f`: `addb %bl, %cl` is modelled as a full-width add.
  - In all 11 the verdict is still backed by real x86 same-class pairs, so these are faults in the witness, not in the verdict.
  - A voter that reports a witness should validate it on x86.

## `shifted`: conclusion

The shift does **not** move the leak out of Revizor's inputs.

- An `lfence` changes no CT-SEQ trace, so the input classes are identical to the siblings'.
- On Revizor's own recorded inputs, all 31 `shifted` programs show at least one class whose wrong-path L1 footprint differs (1 to 61 classes).
- In 30 of 31, that exposure is identical to a sibling of the same violation that Revizor marks model leak (10/10).
- The remaining one, `63831f8e`, has no sibling that violates 10/10, only flaky or safe ones, so it gets medium confidence.

The shift moves the leak out of the **i5's reach**. With the fence directly before the `jcc`, the condition is ready when the branch dispatches, so the wrong path has no time to reach the transmit. Earlier hardware labels already found that `shifted` mitigates.

The consequence: **`shifted` pairs cannot be verified with the current voters.** Spectector upstream has no notion of resolution time, so it will call every `shifted` variant model leak whenever its unfenced sibling leaks, and Revizor calls it safe. The pair is a disagreement by construction.

### What a second voter for `shifted` pairs needs

1. **A speculation model bounded by branch resolution, or real hardware.** Two options:
   - A symbolic option where a `jcc` directly preceded by a barrier (more generally, one whose condition slice is fully fenced) opens no speculative window. This is a changed Spectector voter, so it needs its own dated amendment and probe gate, like hw-rewrites@1.
   - A hardware or timing-accurate run.
2. **Branch training in both directions.** In-place training needs inputs that take both edges. All 31 `shifted` programs already have both in Revizor's recorded inputs.
3. **Cache-line granularity, with inputs that vary bits 6-11 of the transmit address inside a contract class.** These already exist in Revizor's inputs for all 31.
4. **Independence from Revizor.** The obvious candidate is the planted-pointer / contract-front-end harness run on the i5 with a fresh secret. It would add an independent hardware vote, not new coverage. Its Revizor-format adapter failed its gate (2026-12-05 second), so it would need a passing adapter first.

## Limitations

- **Post hoc, not blind.** I read the programs after seeing both verdicts and the hardware results of the siblings. Categories and confidence are judgement, recorded with their evidence. Nobody else has reviewed them.
- **One re-run per program**, not the protocol's two. Determinism was not re-tested, though the stored round 6 r1 and r2 outputs also say leak.
- **No timing, lock or predictor model.** The Unicorn wrong-path model is architectural with a forced misprediction. Every claim about what the i5 executes within its window, or past a `lock`, is inference from sibling verdicts, not measurement. No hardware was used.
- **Sibling attribution assumes one cause.** It assumes the sibling's Revizor violation comes from the same branch's wrong path. Each program has a single `jcc`, but a CT-SEQ (no-speculation) contract flags any speculation, store bypass included.
- **The mutation search is not exhaustive** (60 base inputs × 84 single-field mutations). "Not found" is not "does not exist". `2d8d6add` was settled by Spectector's x86-valid counterexample instead.
- **Revizor's observation is approximated** as the union of L1 sets touched, with a page-aligned sandbox. Noise filtering, repetitions and the first-stage 7-of-10 threshold are not modelled.
- **The (b) and (d) rows on `cf_nofence_ess` rest on 1-2 programs each**, with low or medium confidence. The `entry` rows are unexplained.

Scripts used (scratch, not committed): a muAsm concrete replayer, the Unicorn wrong-path and class analysis, and the mutation search. The re-run outputs are in `oracle/build/translate/hw_v1_r6_reread56_*` (gitignored).
