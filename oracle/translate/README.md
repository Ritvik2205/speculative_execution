# Translation layer

Gets our samples into a verifier's input format without changing the program, and makes sure a Spectector verdict counts only when the analysis finished. Built for the ticket "Translation layer between verifiers" (`.scratch/label-verification-replan/issues/12-translation-layer.md`). Terms follow `GLOSSARY.md`.

| file | what it does |
|---|---|
| `asm.py` | assembles x86-64 with llvm-mc; `.text` bytes plus relocations; Intel → AT&T printing |
| `gas.py` | rewrites AT&T text so Spectector reads it the way GAS does: `jcc .±N` → label, numeric local labels → named, `/* */` comments removed, condition-code aliases (`jz`, `cmovz`, `setz`, ...) → the table's spelling, `setc` → `setb` (Spectector maps `setc` wrongly). Lists what Spectector cannot model as **losses** |
| `spectector_verdict.py` | `judge()`: SAFE only if every path finished clean; otherwise ABSTAIN with reasons |
| `spectector_run.py` | batch runner: assemble check → rewrite → Spectector in one container → judge |
| `coverage.py` | how much of each labelled set translates without loss (static pass plus Spectector's own parser) |
| `rewrite.py` | `hw-rewrites@1`: exact rewrites of instructions upstream Spectector cannot read (PHT round 5) |
| `flags.py` | `hw-flags@1`, composed with hw-rewrites@1: keeps the x86 flags in r15 and restates every condition Spectector mis-models before its reader (PHT round 6); gate `flags_gate.py`, per-program check `flags_programs.py` |

`oracle/spectector_oracle.run_spec_gadget` and `SpectectorValidator` use the layer. They compile in the container, rewrite on the host, then analyse in the container. The new status is `abstain` (validator verdict `ABSTAIN`).

## Rules

- **Fidelity.** A rewrite is accepted only if the input and the output assemble to identical `.text` bytes and identical relocations. Anything else is a loss.
- **Unrunnable.** A sample that no assembler accepts is unrunnable and is never handed to Spectector.
- **Abstain, not safe**, when any of these hold:
  - any path has status other than `safe` (`unknown_noninter`, `global_timeout`, `conc_error`), or path records are missing;
  - any path has `unsupported_ins > 0`;
  - any path has `unknown_labels` (an external call halts the path);
  - upstream only: any path has `indirect_jumps` (the fork executes them);
  - a next-path solver query came back with something other than sat or unsat;
  - stdout says `maximum number of steps reached`;
  - `-v 2` was run on a program with no `endbr`;
  - the sample's class has no mechanism under the `-v` used. BENIGN and BROKEN samples are judged normally.
- **Leak** only if the leaking path ran with no unsupported instruction. Under the verdict mapping a Spectector leak is a model leak.
- **InvisiSpec** (`validators/invisispec_validator.py`):
  - output with no recognised marker → ABSTAIN (it was SAFE);
  - a spectre_full "Success" byte counts only if it equals `expected_secret` at that position;
  - with no `expected_secret`, the result is ABSTAIN.

## Checks run (2026-12-01, Mac, emulated amd64 images pinned in `oracle/verifier_versions.json`)

- Kocher's 150 compiled examples, with the paper's own `config`, give the Spectector paper's published verdict on 150 of 150 (60 leak, 90 safe): `results/kocher_upstream.jsonl`.
- Conformance suite: `results/conformance_*.jsonl`.
- Coverage: `results/coverage.jsonl`, `results/coverage_summary.json`.

```bash
python3 -m oracle.translate.coverage [--parse]
python3 -m oracle.translate.spectector_run FILE.s --entry victim [--versions 2] [--class SPECTRE_V1]
python3 -m pytest tests/oracle/test_translate.py
```

## Gotchas

- Spectector reads a file named `config` from the `.s` file's directory when no `--conf-file` is given. Anything copied out of its directory (the Kocher files, for example) must pass `--conf-file` explicitly.
- The realiser (`gen/realize.py`, since ab525eaa8) rewrites `jcc .+N` to jump to the gadget's end. On a 2-byte `jcc .+2` that turns a no-op branch into one that skips the gadget. This layer resolves `.+N` to the instruction it actually targets.
