# Positive and negative controls

`controls.json` is the registry of controls: samples whose leak or safe status is known independently of the verifier under test (`GLOSSARY.md`). It is built by `build_controls.py` and holds no third-party file content. Third-party controls are referenced by repository, pinned commit, path and sha256, and fetched into `third_party/` (gitignored) by `fetch_third_party.sh`.

```bash
bash oracle/controls/fetch_third_party.sh      # clone at pinned commits; nothing is executed
python3 oracle/controls/build_controls.py      # rewrite controls.json, print a tally
bash oracle/controls/run_spectector_selftest.sh   # Spectector's own regression script, inside the pinned image
```

No verifier has been run on the leak and safe controls. That is "PoC harness validation" and "Blind-spot matrix". The one thing run is Spectector's own regression script (below).

## Spectector's regression script (run 2026-11-30)

Run inside `ghcr.io/ritvik2205/specdiscover-spectector@sha256:68fcf243...`, whose `src/` and `tests/` are byte-identical to spectector/spectector at 839bec7d.

- Output is not byte-identical to the shipped expected file: 1409 lines against 1406.
- The 3 extra lines are status lines in the one non-interference case (`[Found data leak]`, `[No control leak]`, `[path is unsafe]`). The source at that commit prints them; the expected file lacks them. The verdict line (`[program is unsafe]`) and every other line match.
- The difference repeats on every run.

So the script as shipped exits 1 at this commit, for a logging reason. As a check on our installation it passes on content. It covers one non-interference verdict only, so it says little about verdicts in general.

## What is in it (191 entries)

| source | positive | negative | other |
|---|---|---|---|
| Own hand-written gadgets (from `oracle/conformance/`) | 2 | 8 | 1 broken |
| Kocher's 15 examples, compiled by Clang and ICC for the Spectector paper | 58 | 54 | 38 reproduction only |
| Revizor programs found on the i5 (3 per class: V1, V4, L1TF, MDS), each with its fully fenced version | 12 | 12 | |
| Revizor's own V2 and return-misprediction test programs, with fenced twins | 2 | 2 | |
| Spectector's regression tests | | | 1 reproduction only |
| The one generated V2 sample Spectector-Combined reported | | | 1 candidate |

## Fields

- `role`: `positive`, `negative`, `broken`, `reproduction` (checks that a tool reproduces its own published result; says nothing about leaks), or `candidate` (not a control yet).
- `expected`, `expected_basis`, `reason`: the expected verdict under the primary leak definition and how it is known. The basis vocabulary is in the file's `basis_vocabulary`.
- `published`: what the Spectector paper reports for that file (Fig. 7 and its text). This is a verifier's verdict, not the expected verdict.
- `facts`: counts of conditional branches, cmov and lfence in a Kocher assembly file.
- `harness_fit`: whether a Kocher example fits the harness's V1 driver directly, needs an adapter, or needs a different attacker.
- `formats`: which verifier inputs the control exists in. `purposes`: what it is for.

## Limits

- Only 5 expected verdicts are measured (own F-1, F-2, BR-1, V4-1, V4-2). The 58 Kocher positives are known from the literature only; the 14 Revizor positives are model leaks from Revizor itself.
- Controls that two verifiers can both judge exist for Spectre V1 only. Store bypass has 2 own controls; V2, return misprediction, L1TF and MDS have Revizor-format controls only.
- Kocher "fenced" files are negative controls only when they carry at least as many lfence as conditional branches (a count, not a proof of coverage). 8 ICC files fail that count and are kept for reproduction only.
- The Revizor controls are three per class, the first three by id among programs with a violation in 3 of 3 runs and none in 3 of 3 when fully fenced. `revizor_eligible_groups_per_class` gives how many more qualify.
