# Verifier conformance suite

46 small hand-written x86-64 samples (45 from 2026-11-30, V4-4 added 2026-12-18). Each one aims at a single blind spot of a verifier (Spectector upstream and the combined fork, the speculative emulator, InvisiSpec, Revizor), taken from the verifier sheets in `docs/research/2026-11-18-verifier-internals.md` (branch `research/verifier-internals`) and the Revizor sheet. Terms follow `GLOSSARY.md`.

The suite holds samples and expected verdicts only. No verifier has been run on it; that is the blind-spot matrix run.

## Layout

- `samples/*.s`: one victim per file, AT&T syntax, `#` comments only, `victim` first in the file (upstream Spectector starts at pc 0), named `.L` labels (Spectector's parser does not read numeric local labels).
- `manifest.json`: one entry per sample.
- `support/ext_stubs.s`: the external callees for F-7 and B-2. Linked into a harness binary, never given to a static verifier.
- `support/functional_driver.c`, `check_suite.py`: static checks and a functional run.

Samples follow the proof-of-concept harness contract: `victim(x)` with the harness owning `array1`, `array1_size`, `array2`, `temp`, and for store bypass `ptr_slow` and `slot`. The V2 samples also define `fnptr`, `leaky` and `benign_target`.

## Manifest fields

- `expected`: the verdict under the primary leak definition (the secret is recovered as the attack's proof of concept describes), on the i5-8300H: `leak`, `safe`, `broken`, `unrunnable` (does not assemble) or `undetermined`.
- `expected_basis`: how well the expected verdict is known.
  - `measured`: this instruction sequence ran on the i5 harness (ticket "Proof-of-concept harness design").
  - `architecture`: follows from documented instruction semantics. Harness run still owed.
  - `reasoned`: argued from the mechanism. Harness run still owed.
  - `open`: no defensible prediction; the harness decides.
- `justification`: why the expected verdict holds.
- `predicted`: what each verifier is predicted to return today, from reading its source. These are predictions to test, not results. "must map to abstain" marks a SAFE the translation layer has to turn into abstain.
- `harness_driver`: `v1`, `v4`, or `null` when no harness driver exists yet. `needs` lists anything else a run requires.

Only 5 of the 46 expected verdicts are `measured` (F-1, F-2, BR-1, V4-1, V4-2). The rest become known when the harness runs them.

## Groups

| ids | what they probe |
|---|---|
| F-1 to F-7, B-2 | no fence, lfence, sfence, mfence, cpuid; a fence reached through a local call and through an external call; an external call that is not a fence |
| P-1 to P-3 | lfence at entry, between the two loads, at the tail |
| D-2 to D-4 | transmit on the taken path; its fenced twin; a fence on the path that does not leak |
| R-1 to R-4 | low-byte, high-byte and `r9w` registers; zero-extension that makes a sample safe |
| M-1 to M-6 | cmov, xchg and set* on the secret's data path, in spellings Spectector supports, lacks, and maps wrongly |
| B-1, B-3, B-4, B-5, J-1 | `jcc .+2`, clflush, two samples no assembler accepts, an indirect jump before the gadget |
| L-1 to L-4, Z-1 | leak on the second loop iteration, gadget past the step budget, transmit 30 and 60 instructions into the wrong path, a non-linear path condition |
| W-1, W-2, BR-1 | masked index and no secret-dependent load (known safe); no bounds check (broken) |
| V4-1 to V4-4 | store bypass, its fenced twin, a split store; V4-4 is V4-2 with `mfence` for `lfence` (added 2026-12-18, expected verdict written before any run; the one store-bypass negative Binsec/Haunted can decode; not in the frozen controls registry; harness run staged by `oracle/haunted/stage_v4_mfence_i5.py`) |
| V2-1 to V2-3, RET-1 | indirect call with and without `endbr64`, memory-indirect call, overwritten return address |
| A-1 | a transmitter whose secret-dependent address bits Revizor's sandbox mask removes |

## Not in the suite

- RSB underflow to the branch target buffer (RETBLEED) and Inception: no verifier models them and no voting verifier exists for those classes.
- Faulting loads (Meltdown, L1TF, MDS): they need a kernel-side secret and are verified by Revizor only.
- InvisiSpec output-parser cases (output with no marker, a "Success" line that is not byte-matched): these test our wrapper, not a sample, and belong with the translation layer's tests.
- arm64 `dmb` as a barrier: the emulator has no speculative vote, and the suite is x86.
- `_mm_lfence()` compiled from C at -O0: whether GCC emits a call is still unchecked. F-7 tests the call form directly.

## Checks

```bash
python3 oracle/conformance/check_suite.py                # manifest, shape, assembles or is rejected as expected
python3 oracle/conformance/check_suite.py --functional   # also call each victim in bounds (x86-64 Linux, or macOS under Rosetta)
```

The functional run shows a sample executes and returns. It is not evidence about speculation.
