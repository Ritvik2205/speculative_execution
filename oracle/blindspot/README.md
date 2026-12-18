# Blind-spot matrix

Every verifier on every control and conformance sample: verifier × sample → verdict, scored against the sample's expected verdict, with each miss and false alarm explained. Built for the ticket "Blind-spot matrix" (`.scratch/label-verification-replan/issues/10-blind-spot-matrix.md`). Terms follow `GLOSSARY.md`; voting rules follow `docs/prereg/2026-11-30-agreement-rules.md`.

| file | what |
|---|---|
| `run_spectector.py` | Spectector runs that were missing (Kocher without the paper's policy, Spectector-Combined on everything, L-1/L-2 with a 3600 s cap) |
| `run_emulator.py` | the speculative emulator (`oracle/spec_emulator.py`) on the suite and on the 24 Revizor control programs |
| `build_matrix.py` | joins every result into `results/matrix.jsonl` (one row per sample, one cell per verifier) and `results/summary.json` |
| `results/*.jsonl` | per-verifier verdicts, ids only (no third-party content) |
| `results/invisispec_gate.json` | the InvisiSpec lfence control |
| `oracle/haunted/results/haunted.jsonl` | Haunted on the 32-bit ports (written by `oracle/haunted/run_haunted.py`) |

```bash
python3 -m oracle.blindspot.run_spectector kocher_upstream_noconf kocher_combined_v1 conformance_combined conformance_upstream_long
python3 -m oracle.blindspot.run_emulator suite && python3 -m oracle.blindspot.run_emulator revizor
python3 -m oracle.haunted.run_haunted
python3 -m oracle.blindspot.build_matrix
```

Inputs also read: `oracle/translate/results/` (Spectector upstream on the suite and on Kocher with the paper's config), the harness verdicts from the gate run (`harness_default.jsonl`, `harness_mitoff.jsonl`, copied from the gitignored `scored.json` of runs `default_261205_190552` and `mitoff_261206_001137` on branch `harness/poc`), and the Unicorn broken check (`broken_check.jsonl`, driver on branch `prototype/archleak`).

## Cell outcomes

`hit` (verdict matches expected), `miss` (expected leak or broken, got safe or not broken), `false_alarm` (expected safe, got leak), `abstain` (abstain, flaky, unrunnable, timeout), `out_of_model` (the verifier cannot express the sample or its class), `circular` (the expected verdict came from this verifier), `not_run`, `no_expected` (reproduction rows and candidates).

## Samples

225 rows:
- the 45 conformance samples, with the 11 own controls folded in;
- 150 Kocher compilations, of which 111 have an expected verdict and 39 are reproduction-only;
- 24 Revizor hardware programs;
- 4 Revizor upstream V2 and return-misprediction programs;
- 1 Spectector self-test;
- 1 generated V2 candidate.

The 3 FastSpec gadgets are not in either registry. They belong to the ticket "FastSpec released-gadget audit".

## Result (2026-12-06)

| verifier | hit | miss | false alarm | abstain | out of model | circular | not run | no expected |
|---|---|---|---|---|---|---|---|---|
| harness (contract front end) | 74 | 0 | 0 | 0 | 109 | 0 | 42 | 1 |
| Spectector upstream | 135 | 2 | 3 | 45 | 0 | 0 | 3 | 38 |
| Spectector-Combined | 136 | 7 | 2 | 39 | 0 | 0 | 3 | 39 |
| InvisiSpec | 0 | 0 | 0 | 2 | 0 | 0 | 224 | 0 |
| Revizor | 0 | 0 | 0 | 0 | 198 | 28 | 0 | 0 |
| speculative emulator | 4 | 2 | 0 | 0 | 214 | 0 | 6 | 0 |
| broken check (Unicorn) | 76 | 0 | 0 | 0 | 109 | 0 | 28 | 13 |
| Haunted (2026-12-18, with -m32 rebuilds) | 62 | 2 | 0 | 62 | 36 | 0 | 61 | 3 |

Per class: `results/summary.json` → `<verifier>.by_class`. The 2026-12-18 regeneration added one row, conformance V4-4 (V4-2 with `mfence`, not a control), which moves every other verifier's `not run` or `out of model` by one; nothing else changed for them.

### Which verdicts the audit may count

- **Harness:** counts for V1 and store bypass, as decided in "Proof-of-concept harness validation". It is the only verifier with no miss and no false alarm here. The expected verdicts it is scored against were reasoned or taken from the literature before the gate run, except the 5 measured with the harness prototype ("Proof-of-concept harness design").
- **Spectector upstream (V1 voter):**
  - It counts through the translation layer, with the caveats under "Misses and false alarms".
  - It gives a false safe on `sfence`.
  - It gives false alarms when no public-inputs policy is passed (`kocher/intel/15/lfence.o2` and W-1) and on `movz` (R-3).
  - On Kocher it reproduces the paper on 150/150 with the paper's config, and on 147/150 with our default policy: 2 false alarms and 1 timeout.
  - L-1 and L-2 (the transmit on a later loop iteration) do not finish in 3600 s, so they abstain.
- **Spectector-Combined:**
  - It is not a V1 voter under the mapping, and its V1 runs show why: 5 V1 misses, 3 of them Kocher leaks that upstream finds.
  - Its votes stay as decided: V2 `-v 2` on code with `endbr` (V2-1 leak, V2-2 abstains for lack of `endbr`), and return misprediction `-v 5` as model leak only.
  - On store bypass (`-v 4`) it finds V4-1, is right on V4-2, and misses V4-3 (split-width stores). It is not a store-bypass voter.
- **InvisiSpec: no vote.** It fails the lfence control (below), so it was not run further.
- **Revizor:**
  - It cannot express any symbol-contract sample.
  - On its own 28 programs the expected verdict *is* Revizor's label, so the matrix holds no test of Revizor's correctness.
  - Repeatability comes from "Revizor flake re-run".
- **Speculative emulator: no vote** (already killed in `oracle/spec_emulator_validation.md`).
  - It has no symbol layout for `victim(x)` samples. Its raw verdicts there are kept in `raw_verdict` but carry no information; predictions on them are "untestable".
  - On Revizor V1 programs it finds 4 of 6 (one original leak, three fenced versions safe).
- **Broken check:** 76/76 against expected, including BR-1. It is the speculation-off column for every `victim(x)` sample. It cannot express Kocher's non-contract shapes.
- **Haunted** (added 2026-12-18, `oracle/haunted/README.md`): run on 32-bit ports of 8 conformance samples (V4-1, V4-2, V4-3, F-1, F-2, F-4, W-1, BR-1), each with a speculation-off run.
  - Store bypass: model leak on V4-1 and V4-3 (hits; Combined misses V4-3), unrunnable on V4-2 because the pinned decoder has no `lfence` (`0f ae e8` is "unsupported"). The `mfence` twin of V4-2 is Secure; since 2026-12-18 it is scored on its own row, conformance V4-4 (expected safe, reasoned, written after the Haunted run; harness run staged for the i5).
  - V1 sanity: F-1 hit, W-1 hit, BR-1 broken (hit), F-2 unrunnable (`lfence`), F-4 Secure (no expected verdict).
  - Out of model: every Revizor program (64-bit; the decoder reads IA-32 only) and the V2 and return-misprediction samples. The other conformance samples are `not_run` (portable to IA-32, not ported).
  - Kocher (2026-12-18, second run): cells from gcc `-m32` rebuilds of the same C source (`oracle/haunted/run_m32.py`). That is a different binary; the expected verdict carries over only when the rebuild has the registry file's shape. `any` rows: 56 hit, 2 miss (06.o2: gcc masks the index, so the rebuild is safe), 2 no_expected (08.o2: branch, not cmov). `lfence` rows abstain (not rebuildable by gcc; undecodable anyway). SLH rows not run. Each rebuild serves a Clang row and an ICC row.

### Misses and false alarms, explained

| verifier | sample | expected → got | why |
|---|---|---|---|
| Spectector upstream and Combined | conformance F-3 | leak → safe | `sfence` is translated to `spbarr` (`x86_table.pl:27`); on hardware it orders stores only, and the harness recovers the secret |
| Spectector upstream and Combined | conformance BR-1 | broken → safe | the leak is architectural; non-interference compares speculative with non-speculative traces, so an architectural leak is invisible by design. The broken check catches it, which is why every sample gets one |
| Spectector upstream and Combined | conformance R-3 | safe → leak | `movz` from `%ah` is modelled as a plain move, so `x >> 8` stays attacker-controlled (predicted) |
| Spectector upstream and Combined | conformance W-1 | safe → leak | without a `low` policy array1's contents count as secret and steer a wrong-path address (predicted) |
| Spectector upstream | kocher/intel/15/lfence.o2 | safe → leak | only without the paper's public-inputs policy; with it, safe as published. (`kocher/clang/15/slh.o2`, a reproduction row, flips the same way) |
| Spectector-Combined | conformance L-4 | leak → safe | the fork runs at `-w 50`; the transmit is 60 instructions into the wrong path (predicted budget artefact) |
| Spectector-Combined | conformance V4-3 | leak → safe | memory is a map of whole words, so a 4-byte store at +4 is an unrelated cell to the 8-byte load (predicted as unclear) |
| Spectector-Combined | kocher/clang/09/any.o0, kocher/intel/06/any.o0, kocher/intel/06/any.o2 | leak → safe | not a window effect (traces of 8–15 steps). On intel/06/any.o2 the fork's solver finds differing load addresses (`512+1046 ≠ 0+1046`) and still prints "No data leak", so the miss is in the fork's leak check. Cause not traced further |
| speculative emulator | revizor/SPECTRE_V1/…174923 and …175049 originals | leak → safe | "no speculative difference within any contract class": only the first execution of each branch is explored (known limit) |

### Conformance predictions

Each `predicted` entry in `oracle/conformance/manifest.json` is scored in `matrix.jsonl` → `predictions` and summarised in `summary.json` → `predictions`. Predictions about raw Spectector that the translation layer deliberately changes are scored as "superseded" or "mapped to abstain as required", not "refuted":
- the layer now rewrites `cmovz`, `setz`, `setc` and `jcc .+2`;
- it refuses `%ch`, `%r9w`, `cpuid` and `clflush`;
- its assembler check rejects B-4 and B-5.

Two predictions are refuted:
- J-1 under Combined: predicted model leak, but the step budget makes it abstain.
- L-1 under upstream: predicted model leak, got unrunnable. It was rerun with a 3600 s cap (`conformance_upstream_long.jsonl`), and L-1 and L-2 were both still killed at the limit. In both runs Spectector had already printed `[Found data leak]` with a counterexample before the kill. Under the current judge a killed run is unrunnable, whatever it printed. Counting a printed leak witness from a killed run as `leak` would need a dated amendment to the agreement rules. Spectector-Combined finishes L-1 as leak.

The InvisiSpec predictions are untested: its gate failed, and the harness attacker does not fire in gem5.

### Error correlation (Spectre V1 only)

On the 62 V1/benign/broken samples where both decided, the harness and Spectector upstream share no error. The harness makes no error at all there, so correlation cannot be estimated from these controls. That is stated, not counted as independence.

Spectector upstream and Combined share 4 of their errors (F-3, R-3, W-1, BR-1), consistent with counting them as one code base.

V2, return misprediction, L1TF and MDS controls are Revizor's own programs, so no two verifiers decide on the same non-circular controls there. Store bypass has the harness and Combined on 3 samples, and since 2026-12-18 the harness and Haunted on 2 (V4-1, V4-3: both leak, both agree, neither errs). With no errors on either side, error correlation is unmeasured outside V1.

### InvisiSpec lfence control

Config as in `oracle/validators/invisispec_validator.py`; record in `results/invisispec_gate.json`.
- InvisiSpec's reference PoC (`oracle/validators/reference/spectre_full.c`) recovers the planted string.
- The same program with an inline-asm `lfence` after the bounds check also recovers it: 6/6 bytes, with the fence confirmed in the disassembly between the `jae` and the `array1` load. This matches the source reading in "Spectector, InvisiSpec and emulator internals" (lfence decodes to a flag the out-of-order core never reads).
- The harness attacker does not fire under gem5 at all: 0 probe hits on any value at 200 rounds. It needed two gem5 adaptations, both in the gitignored build copy only:
  - a doubled `rdtscp`, because a single pair does not wait for the load in gem5 O3, as in InvisiSpec's own PoC;
  - a `sched_setaffinity` stub, because gem5 SE does not implement it.

## Limits

- One CPU for every hardware verdict (i5-8300H).
- Revizor is only ever tested against itself here.
- The Spectector runs are emulated amd64 on a Mac with the pinned images.
- InvisiSpec was not run on any sample beyond the gate.
