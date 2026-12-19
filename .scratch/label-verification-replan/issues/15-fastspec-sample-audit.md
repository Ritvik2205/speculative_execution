# FastSpec released-gadget audit

Type: task
Status: claimed
Blocked by: 05, 07, 10, 12, 41
Label: wayfinder:task
Map: ../map.md

## Question

Audit a stratified sample of FastSpec's released gadgets (seed, compiler, mutation type; "spectre" and "benign"; on disk under `oracle/build/ext/fs_sample`, never committed) with the harness (tests 1 and 2) and the other admitted verifiers. Report how many released leaking gadgets actually leak, how many are broken, and how many benign ones leak. This measures the published dataset the way the supervisor asked, without contacting authors.

Input (2026-11-30, from "Pre-registered agreement rules"): labels follow the primary rule in `docs/prereg/2026-11-30-agreement-rules.md`; report in its format.

Input (2026-12-06, from "Proof-of-concept harness validation"): FastSpec mutations write `%rsp` and callee-saved registers, so released gadgets only run through the harness register shim (`-DREGISTER_SHIM`, verdicts flagged `register_shim`). FastSpec's public repository has no test harness to compare with. The 3 gadgets drawn (01240, 01904, 00066; only Kocher examples 1, 2, 3, 11, 13 fit the V1 driver) all leak on 5/5 seeds and are not broken.

Input (2026-12-06, from "Blind-spot matrix"): the 3 FastSpec gadgets are in neither the controls nor the conformance registry, so the matrix has no FastSpec row. Spectector's known errors (`sfence` false safe, `movz` and missing public-inputs false alarms) are listed in `oracle/blindspot/README.md`; check gadgets for them before counting a Spectector verdict.

## Comments

**2026-12-19, decisions (owner).**
1. Go-ahead to compile and run **about 120** released FastSpec "spectre" gadgets in the harness on the i5: stratified by Kocher seed (only 1, 2, 3, 11, 13 fit the V1 driver) × compiler (intel, clang, victim) × split (train, test), about 4 per cell, fixed seed, list frozen in a dated prereg amendment before any run. Nothing from them is committed.
2. Benign: Spectector on a stratified sample of about 100 benign files (same amendment), known-error checks applied, reported as symbolic only (no hardware voter).

**2026-12-19, sample drawn and pre-registered (agent).** Prereg amendment 2026-12-19 ("FastSpec released-gadget audit, sample and voters"), written before any run.
- Code: `oracle/audit/fastspec_audit.py` (`draw`, `spectector`, `broken`); sample `oracle/audit/inputs/fastspec_sample.json` (sha256 `474d0068…add18`, seed 20261219).
- Spectre frame: 1,994 of 6,000 released spectre files (319 SpectreGAN with no seed example; 3,661 mutations of examples the V1 driver does not fit; 26 do not assemble). Sample 120 = 4 × 30 cells (example 1/2/3/11/13 × intel/clang/victim × train/test), none short.
- Two frame bugs found and fixed before drawing: the harness `stage.py` victim count read comments, so it dropped every clang mutation of examples 2, 3, 11, 13; and names like `clang11.1ker_` fell outside the mutation pattern. Neither touched the 3 gadgets of "Proof-of-concept harness validation" (all three are in the corrected frame).
- Benign: objdump listings, not source. One function per file (≥ 5 instructions, same seed); converted to AT&T by rebuilding addresses from instruction sizes (zero disp8 kept with `{disp8}`, padding nops resolved by 16-byte alignment, calls always external), accepted only when every in-function target lands on an instruction start and every rip-relative annotation matches. 60 of 100 convert and assemble, 39 do not, 1 has no eligible function.
- Harness staging: `oracle/harness/stage.py --fastspec-audit` on `harness/poc` (worktree `../SpecExec-harness`, uncommitted): 120 FastSpec + 46 V1 contract controls (Kocher 20 positive / 17 negative, conformance F-1 and V1 negatives/broken). About 4 min of i5 time at 5 seeds × 2 tests. Staged locally at `oracle/build/fastspec_harness_stage/` (gitignored).
- **i5 launch waits on the class top-up** (running to about 22 Dec); it can share the slot with the Haunted V4-4 contract run. Owner steps:
  1. `rsync -a oracle/build/fastspec_harness_stage/ i5:~/fsaudit_stage/`
  2. `ssh -t i5 'echo off | sudo tee /sys/devices/system/cpu/smt/control; sudo PHASES=contract bash ~/fsaudit_stage/harness/run_validation.sh'` (default boot, not `mitigations=off`)
  3. `rsync -a i5:~/fsaudit_stage/out/ oracle/build/fastspec_harness_stage/out/`, then score with `harness/report.py`.

**2026-12-19, symbolic and broken-check results (agent; harness still to run).** `oracle/audit/inputs/fastspec_spectector.jsonl`, `fastspec_broken.jsonl` (names and verdicts only). Two runner fixes on the way (sample ids used as file names: slashes, then over-long C++ names; now group + hash), no verdict changed by them.
- **Emulator broken check, spectre 120:** 2 broken (secret-dependent with speculation off), 118 not broken.
- **Spectector, spectre 120:** 57 model leak, **0 safe**, 63 abstain (42 one unsupported instruction on path 0, 12 leaking path skipped an unsupported instruction, 7 translation lost a register/memory form, 2 J1 `sfence`). Judged 57/120 (47.5%), all model leak. By example: 1 9/24, 2 10/24, 3 12/24, 11 12/24, 13 14/24.
- **Spectector, benign 100:** 40 not run (39 conversion, 1 no function), 50 abstain, 7 safe, **3 model leak** (of 10 judged).
- **Known-error checks:** no high-byte `movz` (R-3) in any model-leak file; no spectre safe, so the `sfence` false safe cannot apply. Every run used the default policy (J3: FastSpec declares no public inputs), so the "missing public-inputs" false alarm can apply to any model leak, especially the 3 benign ones. They are tier C, not hand-read.
- **Predictions so far:** Spectector judges at most 60%: **held** (47.5%). Model leak on at least 80% of judged spectre: **held** (100%). Model leak on at most 10% of judged benign: **missed** (3 of 10; n = 10, default-policy caveat). Harness and broken predictions wait for the i5 run.
- Under §5's fallback no FastSpec file is verified yet: leak needs the harness.
