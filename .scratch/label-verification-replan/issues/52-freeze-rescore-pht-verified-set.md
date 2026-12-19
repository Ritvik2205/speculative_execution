# Freeze and re-score the PHT verified set

Type: task
Status: claimed (freeze and re-score done; hard negatives wait for an amendment)
Blocked by: none (51 resolved 2026-12-18)
Label: wayfinder:task
Map: ../map.md

## Question

After PHT round 6, what is the frozen PHT verified set, and how does it look when re-scored the way a sceptical reviewer would score it? Freeze the set (programs, pair sides, per-verifier verdicts, tiers) at a commit, then report under the post hoc analyses already pre-registered (amendment 2026-12-17 second: label source out of the quorum on items it labelled, cluster bootstrap by gadget core, degenerate-branch label errors as their own category) plus hard negatives (masked indices, data-dependent non-transmitting code; draft in commit 22eed9edb), which need a dated amendment before they run. Coverage work aimed at the 10% bar stops here: the rule is rejected and prereg §5's fallback wording governs. Plan of record 2026-12-18, Path A step 1–2 (`assets/2026-12-18-strategy-review.md`, after Arp et al. USENIX Sec 2022 P1/P2 and PrimeVul's sample audit).

## Answer (partial, 2026-12-18)

Owner: freeze now, round 6's 50 disagreements uncategorised. read_by: agent (Claude); not yet reviewed by a person.

- **Frozen:** `oracle/audit/frozen/pht_r6/` (`verified_set.jsonl` 858 rows = 546 programs/samples across sets and sides; `verified_samples.jsonl` 26; `manifest.json` with sha256 of every input, built from 264cea39d). Script `oracle/audit/freeze_round6.py`, asserts round 6's 546 of 7,377. By tier: harness leak (A) 308 injected sides; two model leaks (B) 243 hardware sides; verified safe 307. The 50 disagreements stay disagreements, `category: null`.
- **Re-score** (`oracle/audit/results/pht_round6_posthoc/rescore.md`, amendment 2026-12-17 second, post hoc):
  - label source out of the quorum: 414 (5.6%); injected and injected2 lose all verified pairs (23 + 88 → 0).
  - planted-pointer leak as model leak: 546, no change alone.
  - both: **188 (2.5%)**, 152 verified pairs, all hardware (variants 58, variants_pool2 87, counterfactual 5, nofence_pool2 2).
  - degenerate-branch label errors: 263 sides carried over from round 4's control, **none** is in the verified set (all were Spectector-only labels), so no change.
- **Cluster bootstrap:** harness/Spectector 98.6% on 364 programs, but they come from **15 injected cores**; the cluster CI barely widens (0.974–0.997) because agreement is near-uniform, but the effective diversity is 15 gadgets. Spectector/Revizor 76.4% on 212 programs (program level, vs 79.3% on pair sides); clustering hardware programs by Revizor violation group (33 groups, not pre-registered) gives 0.730–0.794.
- **Reading:** under a sceptical score the verified PHT set is the hardware pairs only (152 pairs, two-verifier model-leak tier B and verified safe), resting on 162 hardware programs from 32 Revizor violation groups. The injected set's verified status rests on Spectector having made its labels plus the planted-pointer front end.
- **Not done:** hard negatives (draft 22eed9edb) need a dated amendment before they run.

**2026-12-19, hard-negative amendment drafted (agent), approved by the owner the same day.** Owner: separate probe set (not `controls.json`), expanded to about 45. Prereg amendment 2026-12-19 (second). `oracle/controls/hard_negatives/build_expanded.py` renders 9 mechanisms × 5 variants (`b8`, `b64`, `b12`, `ar`, `rs`; store-data has no transmit variants) plus a plain positive per variant: 48 programs, 43 pairs (28 vs plain, 15 near miss), manifest sha256 `8c2c058b…c240`. Word-secret variants dropped before any verifier ran (broken or no transmit by construction). Lift: 35 wrappable, 13 abstain "no cache transmit" (as designed); 25 hardware-runnable pairs. Lift output in `expanded/lift.jsonl`. Not yet run: Spectector (cluster, 3600 s × 2), broken check, harness (i5, with the `PP-*` gate; can share the ~22 Dec slot).

**2026-12-19, hard-negative runs (agent).** Committed `a086bbed7`, `c277dcb06`. Broken check (`oracle/archleak/tainted.py`): 48/48 not broken (`expanded/archleak.jsonl`). Spectector submitted on the cluster: jobs 3802768 (run 1) and 3802769 (run 2), 12 shards each, `%6`, 3600 s per program, bundle `~/specexec_jobs/hx_spec`, results `eval/cluster_out/hx_spec_r{1,2}/`. Collect with `python3 -m oracle.audit.hard_negatives_spectector collect --r1 eval/cluster_out/hx_spec_r1 --r2 eval/cluster_out/hx_spec_r2` after `rsync -a icf:speculative_execution/eval/cluster_out/hx_spec_r{1,2} eval/cluster_out/`. Harness (i5) still to stage for the ~22 Dec slot.

**2026-12-19, hard-negative harness staged (agent).** Not in parallel with the class top-up or the FastSpec run: all share one core's cache timing, and each launcher turns SMT off and restores it on exit, so runs go back to back in the ~22 Dec slot. `python3 -m oracle.harness.pointer.stage --lift oracle/harness/pointer/results/controls_lift.jsonl --hard-negatives oracle/controls/hard_negatives/expanded/manifest.json --out oracle/build/hx_pointer_stage` (stage checks every file against the manifest sha256): 42 jobs = 7 `pointer/*` gate controls (the 8th, not wrappable, as before) + 35 `own/HX-*` (20 expected leak, 15 expected safe, all load transmit, none needs page 0); 13 HX abstain not staged. Owner steps:
1. `rsync -a oracle/build/hx_pointer_stage/ i5:~/hx_pointer_stage/`
2. `ssh -t i5 'sudo bash ~/hx_pointer_stage/run_pointer.sh'` (gate controls, then HX, same-boot positive controls at start and end; 5 seeds × tests 2,1).
3. `rsync -a i5:~/hx_pointer_stage/out/ oracle/harness/pointer/results/hx/`, then `python3 -m oracle.harness.pointer.report oracle/build/hx_pointer_stage oracle/harness/pointer/results/hx/<run> --out oracle/audit/results/hard_negatives/harness` (programs land in `programs.jsonl` keyed `HX-<mech>__<variant>`).

**2026-12-19, hard-negative Spectector results (agent).** Both runs done, no flaky. Judged 38/48 (prediction ≥30 held): pos and near misses 20/20 leak; SLH and public-index 10/10 safe; sbb and cmov 10/10 timeout; power-of-two mask 5/5 and store-data 3/3 **model leak**, flagged false-alarm candidates (traces: unpinned `sz` and symbolic `tbl` aliasing the frame). Prediction "≥20/43 pairs verified" cannot hold: at most 10 (vs-plain SLH and public-index). The public-index 5 count only if a lift abstention counts as "no harness recovery", and the amendment does not say whether it does (open, owner). Report `oracle/audit/results/hard_negatives/spectector.md`.
