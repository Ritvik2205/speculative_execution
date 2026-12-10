# Audit of assumed and unsourced rows

Type: task
Status: claimed
Blocked by: 05, 10, 12, 41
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
