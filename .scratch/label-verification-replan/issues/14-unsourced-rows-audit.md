# Audit of assumed and unsourced rows

Type: task
Status: closed
Blocked by: 05, 10, 12, 41, 45 (final shares only)
Label: wayfinder:task
Map: ../map.md

## Question

Audit the rows that were assumed or carry no verifier: the 2,029 Debian benign rows assumed safe and the 1,597 v54 rows with no verifier field (including the FastSpec 244, Spectector-benchmark 82 and SafeSide 69 external rows) in `eval/pairs/data/v2/gine_train_labels.jsonl`. Random sample sized for a useful interval; run the admitted verifiers; report the share whose assumed label holds.

Input (added 2026-11-18): per "More samples for thin classes", BHI does not apply to the i5, and our RETBLEED records may be ret2spec (a different mechanism). Include the existing BHI, RETBLEED and INCEPTION records in the audit sample.

Input (2026-11-30, from "Pre-registered agreement rules"): labels follow the primary rule in `docs/prereg/2026-11-30-agreement-rules.md`; report in its format.

Input (2026-12-06, from "Blind-spot matrix"): which verifier verdicts may count is in `oracle/blindspot/README.md`. Spectector upstream misses `sfence`-only fencing (F-3) and architectural leaks (BR-1); the broken check catches the latter. Judge changes wait on "Spectector judge amendments before the audit".

## Progress

**2026-12-10, framing decided (owner): program-level.** The rows are 15-35 instruction windows; ticket 35 already ran every verifier on 3,623 of the 3,626 (the other 3 are filler). Only Spectector judged any (126 rows), so a row-level sample adds nothing. The audit instead maps each row to its source program and asks whether that program carries the row's label. This is an upper bound: a window cut from a leaking program need not contain the gadget. To keep the prereg freeze intact, the mapping is built now; no verifier output is joined until the PHT round 1 report exists.

Row -> program table: `oracle/audit/unsourced.py` -> `oracle/audit/inputs/unsourced_programs.jsonl` (3,626 rows, 1,350 distinct programs).

| family | rows | source program |
|---|---|---|
| Debian benign | 2,029 | package functions; ticket 35: Spectector upstream found no leak on the 220 it judged |
| c_vulns | 552 | on disk (`c_vulns/asm_code`) |
| internal generated (phase7/8/13/14, p11-p19) | 650 | no program recorded |
| FastSpec | 244 | 244 programs, **none on disk**: the local `fs_sample` (7,984 gadgets) holds none of them |
| Spectector benchmarks | 82 | 79 programs, all on disk; 20 rows are round 1 Kocher samples (clang, examples 01-15 and 11ker); 16 are clang examples round 1 never ran (16-24, 05-no-unsigned, 11gcc); 20 gcc, 23 intel, 3 hwsw-contracts |
| SafeSide | 69 | 18 programs; would need running third-party code (owner go-ahead) |

Next, after round 1: join round 1 verdicts for the 20 matched rows; run Spectector (Mac) on the other 59 Spectector-benchmark programs under a dated amendment; FastSpec and SafeSide rows stay unverified unless their programs are fetched (FastSpec) or the owner allows running SafeSide.

**2026-12-10, source programs fetched (owner: "download the required dataset").** Programs on disk under `oracle/build/ext/` (third-party, never committed):
- FastSpec: the dataset ships inside the FastSpec repository (`dataset/dataset_a*`, 5 parts, ~470 MB) but the local clone was sparse. Blobs fetched at commit `813230aa`; only the 244 `spectre_train` gadgets the rows name extracted to `oracle/build/ext/fastspec_dataset/`. 239 of 244 windows occur in their gadget.
- SafeSide: `google/safeside` cloned at `31dca2da` (shallow); the 18 programs rebuilt with the v53 ingest recipe (`clang++ -target x86_64-apple-macos -O<n> -S -fno-exceptions -DSAFESIDE_LINUX=1`, Apple clang 21) into `oracle/build/ext/safeside_asm/`. 67 of 69 windows occur in the rebuilt program, so the rebuild matches what was ingested. Compiled only, nothing of SafeSide executed.
- The table now has `window_in_program` (mnemonics, `callq`/`retq`/`jmpq` folded). c_vulns: 268 match; the 284 that do not are all augmented copies (NOP insertion, local swaps, recomposition).

Still without a program: Debian benign 2,029 (package functions; ticket 35 judged them as windows) and the 650 internal generated rows (no program recorded).

**2026-12-10, verifier runs done; shares wait on round 1 (owner: "write the configs and run spectector").** Committed `df7b46750` (code `fe261ca83`). Run: `python3 -m oracle.audit.unsourced_runs --jobs 6` -> `oracle/audit/inputs/unsourced_spectector.jsonl`, `unsourced_broken.jsonl` (335 (program, class) jobs; verdicts and paths only, no third-party text).

Protocol, fixed before any verdict was read:
- Voters per class as round 1 (`ROUND1_VOTERS`): V1 upstream Spectector; V2 Combined `-v 2` (endbr only); RSB Combined `-v 5` (model leak only); V4 harness only and MDS/L1TF Revizor only, so not run here (the harness and Revizor need the i5, busy with the V1 top-up). New rows therefore reach single_verifier at most.
- Spectector benchmarks (60 programs not in round 1): conf = the program directory's own `config` (rule J3 holds: the source declares it), entry from that config. FastSpec (244): no declared conf, so the default policy, entry `victim_function` (one program has none: pc 0); counts carry the J3 false-alarm note (default policy: 2/150 Kocher, 1/45 conformance).
- SafeSide (18 programs) and 12 of 13 c_vulns programs are Mach-O, which the translation layer cannot assemble. Both rebuilt as ELF from the same sources in `debian:trixie` amd64, Debian clang 19.1.7, `-target x86_64-linux-gnu`, same `-O` level (`oracle/build/ext/{safeside,c_vulns}_asm_elf`, TOOLCHAIN file there). c_vulns function order matches the ingested file; for SafeSide only 20 of 69 row windows occur in the ELF rebuild (vs 67/69 in the Mach-O rebuild), so Spectector judges a rebuild of the same source, not the ingested bytes; every row says which build it had.
- Two runs per program at 300 s; a split is flaky; 9 programs that hit 300 s got a second pair at 3,600 s (L-1/L-2 precedent).
- Broken check (prereg step 1): new `oracle/archleak/contract.py` (archleak-contract@2) on the 298 victim(x)-contract programs (Kocher benchmarks with a named entry, FastSpec). Unicorn differential, 4 secrets, inputs 0..47 and 10^6. The first run was unrunnable on all 298 from two bugs in the check (AT&T `$array1` not aliased; `.cfi`/`.globl` relocations); fixed with regression tests before any result was used.

Coverage (judged = model_leak or safe; leak/safe split not looked at):

| family | jobs | judged | abstain | unrunnable | not run |
|---|---|---|---|---|---|
| Spectector benchmarks | 60 | 58 | 1 | 1 | 0 |
| FastSpec | 244 | 123 | 121 | 0 | 0 |
| SafeSide | 18 | 0 | 14 | 1 | 3 (V4) |
| c_vulns | 13 | 6 | 7 | 0 | 0 |

Abstain causes: FastSpec, instructions upstream Spectector lacks (most often `rep ret`, then `prefetcht0/1`, `rol`/`ror`, SSE; counted from the run logs) plus 15 translation losses and 3 rule J1; SafeSide, `clflush` not modelled (12) and RSB outside `-v 5` (2); c_vulns V2, no `endbr` so `-v 2` speculates nothing (6). These are pre-registered abstains; normalising `rep ret` to `ret` would be lossless but is a translation-layer change shared with round 1, so it is left for a dated amendment, not done here.
Broken check: 294 ran; 4 unrunnable for real reasons (an Intel program calls `__intel_new_feature_proc_init`; 3 hwsw-contracts programs address data inside `.text`); 37 have no victim(x) contract.

Disclosure: before the round 1 report, two verdicts were seen in a smoke run (FastSpec `clang1.1_11_2978…`, Kocher `gcc/02 any.o2`), and the broken-check script printed its totals (39 broken of 294). No leak/safe tally per family or class has been read.

Verifier-free findings (no audit number, from `unsourced_programs.jsonl`):
- `in_gadget_function`: does the row's window lie in the gadget function? FastSpec 239 yes / 5 unknown; Spectector benchmarks 72 yes / 5 no / 5 unknown; SafeSide 12 yes / 42 no / 15 unknown. Most SafeSide rows are windows of libc++ or harness code (e.g. `__pad_and_output`) labelled with the demo's class, so a "program leaks" verdict cannot vouch for them; the report gives the stricter holds-and-in-gadget line beside the upper bound.
- The 650 internal generated rows have no program (written to /tmp temp files at generation), so they cannot be audited at program level; they stay assumed.
- Debian benign 2,029: package functions, judged as windows in ticket 35; not re-run.

To finish: once `oracle/audit/results/pht_round1/report.md` exists (ticket 45), run `python3 -m oracle.audit.unsourced_report --out oracle/audit/results/unsourced` (it refuses before that), paste the per family x class table (label holds, Wilson 95% CI, holds-and-in-gadget, primary-rule buckets) as the Answer, and resolve.

## Answer (2026-12-11)

Report: `oracle/audit/results/unsourced/report.md` (rows in `rows.jsonl`), commit `9fd588947`, run after the PHT round 1 report (phase a) existed. Shares are program-level upper bounds; "in gadget" is the stricter line.

Of the 3,626 assumed or unsourced rows, the label is confirmed for **214** (5.9%), all PHT, all single verifier (tier C) except 6 Kocher rows verified by harness + Spectector:

| family / class | rows | label holds (95% CI) | holds, window in gadget function |
|---|---|---|---|
| Spectector benchmarks V1 | 82 | 73 (0.80-0.94) | 64 |
| c_vulns V1 | 38 | 34 (0.76-0.96) | not computed (no gadget function in c_vulns) |
| FastSpec V1 | 244 | 107 (0.38-0.50) | 106; 34 broken, 103 abstain (unsupported instructions) |
| SafeSide (V1, V2, RSB, V4) | 69 | 0 | 0; all abstain or unrunnable (`clflush`, `-v 2` without `endbr`, RSB outside `-v 5`) |
| c_vulns V2 | 33 | 0 | all abstain (no `endbr`) |
| c_vulns L1TF, MDS, V4 | 133 | 0 | voter (Revizor / harness) needs the i5, not run; shows as all_abstain |
| c_vulns RETBLEED, INCEPTION, BHI | 348 | 0 | no verifier exists |
| internal generated | 650 | 0 | no program recorded |
| Debian benign | 2,029 | 0 | no program; ticket 35 judged them as windows (no leak on the 220 Spectector judged) |

One row's leak label is overturned to safe (a Spectector-benchmarks program judged safe). Transition: leak→leak 214, leak→safe 1, leak→none 1,382, safe→none 2,029.

PHT round 1 rejected the primary rule (coverage: verified set under 10%), so the pre-registered fallback "leak needs hardware, safe needs symbolic" governs: under it **none** of these rows is verified (no hardware verdict on any of them; the Debian rows have no program). The primary-rule shares above are reported as the stricter-than-nothing view, labelled as such.

Conclusion: the assumed and unsourced labels are not evidence. Outside PHT nothing is confirmed; within PHT, FastSpec's V1 labels hold for under half their programs (the rest broken or unjudgeable), and Kocher-family labels hold for about 9 in 10. Rows to keep as verified for training: the 214 above, tier C, with the J3 default-policy note on FastSpec and c_vulns. Everything else stays "assumed" (ticket "Trusted data decision" decides what to do with them).
