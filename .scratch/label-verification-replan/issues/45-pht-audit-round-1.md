# Cross-tool agreement audit, round 1: PHT

Type: task
Status: closed
Blocked by: 44
Label: wayfinder:task
Map: ../map.md

## Question

Run round 1 of the cross-tool agreement audit for PHT (V1, and "V4" rows with a conditional branch), with the round 1 voters frozen in prereg amendment 2026-12-08 (fourth): harness contract front end, Spectector upstream (judge J1–J3), Revizor (10 replays). Report under the pre-registered format, with every amendment applied: rejection judged on V1 controls (amendment 2026-12-08, second), flaky at 10 replays (third), per class (fourth).

Split off from "Cross-tool agreement audit", which keeps the other classes. Its inputs (pre-registration commit, corrected input classes, translation coverage, blind-spot voting, corpus gate, judge amendments, controls, flake results) all apply here.

Input (2026-12-08, from "Harness on the injected V1 pairs"): no pair reaches a verified tier in round 1. Revizor pairs: tier C at most, flake-checked by the top-up (phase a sample may be reported first, amendment 2026-12-08, fifth). Injected pairs: Spectector counted once (it made their labels), tier C. Linux pairs: no voter. Report the harness-judged PHT samples (Kocher, conformance suite, FastSpec gadgets) as the round's verified PHT set, separately from the pairs.

## Progress (2026-12-08)

Audit code committed before any join to the pairs: `b49cc9263` (`oracle/audit/`: rules, sources, stats, run). Pre-registration with all 2026-12-08 amendments: `b5e0164a9`.

Inputs built so far:

- **PHT samples and controls** (`oracle/audit/inputs/pht_samples.jsonl`, `oracle/audit/samples.py`): 194 rows. Kocher 150, conformance V1 and benign 35, Revizor V1 control programs 6, FastSpec's 3 released V1 gadgets. Spectector verdicts re-judged from the stored raw outputs under J1–J3; harness and broken-check verdicts passed through; harness `not_run` is no vote.
- **Broken check on the injected programs** (`oracle/archleak/tainted.py`): ticket 33's differential Unicorn check mapped onto the tainted victim. Mapping chosen here (owner may revise): `sz` = 16; `arr`'s 16 bytes public and fixed; secret = the 32 bytes after `arr`; inputs as in ticket 33; other memory in the low 8 MB reads as public zeros where Spectector would leave it symbolic. Unicorn's flat 64-bit mode cannot touch negative addresses, which the zero world needs, so it runs with paging.
- **Spectector second run on the injected programs** (`oracle/audit/spectector_rerun.{py,sbatch}`): the first run's stdout was not kept and the prereg needs one re-run for determinism. 9,087 programs bundled at `~/specexec_jobs/spec_rerun/`; waiting on cluster access. Same command and the victim's own declared configuration (`zero_world_v1`, J3).

Finding on the way: LLVM 20's `llvm-mc` assembles text that is no x86 instruction (e.g. `sall %r8d, %esi`, a shift by a register other than `%cl`) as an Intel APX instruction with a different meaning. The translation layer now refuses such text (`39762b457`). It changes no committed result (0 of 396 corpus-gate, 150 Kocher, 38 conformance programs), but generator-derived programs, including injected pairs, carry it.

### Deferred: cluster work (2026-12-08)

Owner cannot log into the cluster right now. When access is back:

1. `rsync -a ~/specexec_jobs/spec_rerun/ icf:specexec_jobs/spec_rerun/` and copy `oracle/audit/spectector_rerun.sbatch` to the cluster checkout.
2. `sbatch --propagate=NONE --array=0-39%8 oracle/audit/spectector_rerun.sbatch` (check `oracle/apptainer/spectector.sif` exists on shared storage first).
3. Fetch `eval/cluster_out/spec_rerun/shard_*.tar`, untar into `eval/cluster_out/spec_rerun/`, then `python3 -m oracle.audit.spectector_rerun collect --results eval/cluster_out/spec_rerun --out oracle/audit/inputs/injected_spectector.jsonl`.

Fallback without the cluster: the same 9,087 programs run locally in Docker (amd64 emulation); see timing note below.

**Submitted 2026-12-09:** Slurm job `3781437` (array 0-39, at most 8 at once), `~/speculative_execution/oracle/apptainer/spectector.sif` sha256 `864f8a5d33be2403d4f8816a248adeef93bed9af50620959ff0de01c5a1d766d`. The first run used the pinned Docker image on the Mac (`spectector@sha256:68fcf243…`); the re-run uses the cluster's sif of the upstream image, so a run-1/run-2 difference could also come from the build, and will be checked before any is called flaky.

**Resubmitted 2026-12-09:** in `3781437`, 11 shards finished (0, 8-17). The other 29 failed in 0 s on node `opencast` without writing a log (the node could not open the output file in home), so the node is at fault, not the script. They were resubmitted as job `3781594` (`--array=1-7,18-39%8 --exclude=opencast`).

**Run 2 back 2026-12-10:** all 9,087 programs have output: 9,024 finished, 63 were killed at the 300 s limit (rc 137). Collected per side: leak side 2,409 model_leak, 405 unrunnable, 3 flaky; safe side 2,915 safe, 486 unrunnable, 52 flaky. Unrunnable = the assemble gate (396 APX, 321 undefined `.Lc` labels, 174 invalid operand, 4 duplicate labels): the same in both runs. All 55 flaky rows are a run-2 timeout on a program that finished in run 1 (run-1 times 89-987 s on the Mac; the cluster's `damnii12` shards ran about 4x slower than `saxa`). That is node speed, not a changed verdict. The 63 timed-out programs were re-run with a 1,800 s limit as job `3783264` (shards 900-903, into `eval/cluster_out/spec_rerun_long/`); their results replace the timeouts before the file is committed, and the ticket keeps both counts.

**Broken check done 2026-12-10 (`archleak-tainted@2`):** 6,270 programs: 4,740 not broken, 250 broken, 1,280 unrunnable (389 fault on every input, 317 undefined `.Lc` labels, 396 APX-only, 178 other assembler errors). The first full run (`@1`, never committed or joined) filled `arr` with a seeded draw that came out as 16 x 0x55, so a pointer loaded from `arr` was non-canonical. Fixed to zeros (Spectector leaves `arr` symbolic) in `17e349649`. Between the runs: 381 unrunnable -> not broken, 1 not broken -> unrunnable, the 250 broken programs are unchanged. Recorded as a bug fix found before any join.

**Spectector run 2 final 2026-12-10:** the 63 timeouts all finished under the 1,800 s limit (job `3783264`, rc 0) and replace the 300 s records (kept in the shard tars). Final per side: leak 2,412 model_leak, 405 unrunnable; safe 2,967 safe, 486 unrunnable; **0 flaky**. The 55 earlier flaky rows became 52 safe and 3 model_leak, each matching run 1. Spectector is deterministic on these programs across the Mac Docker image and the cluster sif.

**Round 1 report 2026-12-11 (phase a, amendment 2026-12-08 fifth):** `python3 -m oracle.audit.run --out oracle/audit/results/pht_round1 --phase a --spectector oracle/audit/inputs/injected_spectector.jsonl --emulator oracle/audit/inputs/injected_broken.jsonl --samples oracle/audit/inputs/pht_samples.jsonl` -> `oracle/audit/results/pht_round1/report.md`, commit `9fd588947` (audit code `38bc12a49`, clean). No harness file for the pairs (ticket 43: wraps none).
- **Primary rule REJECTED** (§5, second test): verified set 26 of 7,033 audited V1 samples (0.4%, < 10%). First test passes: 64/64 negative controls ok, 21 positive ok, 0 missed, 41 uncovered, 0 false leak.
- Pairs: 0 verified pairs in any set; injected 5,774 of 7,076 sides single verifier (Spectector), the rest broken or unrunnable; linux all abstain; Revizor 20 of 317 programs flaky (6.3%, prediction < 5% missed).
- Samples: 26 verified leak + 22 verified safe; 2 negative-control disagreements; Spectector default-policy false alarms 2 of 61 (R-3, W-1).
- No program has two voters, so pairwise agreement and alpha are undefined; the "≥ 85% Spectector/Revizor agreement" prediction is untestable this round.
- Per prereg §5 the fallback "leak needs hardware, safe needs symbolic" applies and the paper must say so. Phase b (on the i5, pass 6/7 at 01:25 today, ~9 h left) only adds Revizor-only pair verdicts (tier C), so it cannot lift the verified share past 10%; rerun with `--phase b` when it lands to refresh the flaky numbers, then resolve.

## Answer (2026-12-11)

Final round 1 with the whole top-up (phases a, b, c; `--phase b`): `oracle/audit/results/pht_round1/report.md`. Same command as the phase a run plus `--phase b`.

- **Primary rule REJECTED** (prereg §5, second test): verified set 26 of 7,377 audited V1 programs and samples (0.4%, < 10%). The first test passes: 0 positive controls missed, 0 negatives labelled leak (64/64 ok); 41 positives uncovered, including the 3 Revizor V1 controls, which are now 10/10 vulnerable but have Revizor as their only voter (tier C).
- **Cause is coverage, not wrong answers:** no program has two voters. Pairs carry Spectector only (injected) or Revizor only (hardware); the harness wraps none of them (ticket 43). Pairwise agreement and Krippendorff's alpha are undefined; the "≥ 85% Spectector/Revizor agreement" prediction is untestable this round.
- **Revizor (661 programs, 10 replays):** 285 vulnerable, 333 mitigated, 36 flaky (5.4%; prediction < 5% missed narrowly), 7 unrunnable. One 3-run "mitigated" label went flaky in phase b.
- **Verified PHT set** = the harness-judged samples: 26 verified leak, 22 verified safe (Kocher, conformance, FastSpec). Spectector default-policy false alarms 2 of 61 negatives (R-3, W-1).
- **Consequence (pre-registered):** the fallback "leak needs hardware, safe needs symbolic" governs PHT labels; the paper says so. Under it the hardware pairs' leak sides (285 vulnerable programs) can count, injected and Linux pairs cannot.

What would lift coverage is a second voter on the pairs: the planted-pointer front end ("Planted-pointer front end for pointer-chasing gadgets") for the injected pairs, or Spectector on the hardware pairs (`pairs_hw`, currently not run: prediction row "Spectector not run on them").

**Correction 2026-12-11 (same day):** `pht_samples.jsonl` had been built before the top-up, so the 6 Revizor control programs carried no Revizor or broken-check vote in the final report above. Rebuilt with `python3 -m oracle.audit.samples` (only those 6 rows change) and the report rerun: 3 negative and 1 positive control move from all_abstain to single_verifier. Rejection, controls test and every other number unchanged.
