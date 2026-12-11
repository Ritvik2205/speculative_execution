# Cross-tool agreement audit, round 2: PHT (Spectector on the V1 hardware programs)

Type: task
Status: closed
Blocked by: 45
Label: wayfinder:task
Map: ../map.md

## Question

Does adding Spectector upstream as a second voter on the V1 hardware programs (prereg amendment 2026-12-11) give PHT pairs two voters, and how well do Spectector and Revizor agree where both judge?

## Progress

- Amendment 2026-12-11 written before any run (`d765d98a7`). Runner `oracle/audit/hw_spectector.py` (`b08546d2e`): 664 programs (661 pair programs + 3 V1 positive controls), all found locally by sha256; 1,582 pair sides. Two runs at 300 s, none killed.
- Static translation coverage was 243/664 lossless; at run time Spectector's own parser rejects 229 of those (`lock` prefix, `bt*`, `bsf`, `bswap`, as ticket "Translation layer" predicted for Revizor programs). Result: 14 programs judged, 650 abstain.
- Fixed on the way: `pht_samples.jsonl` predated the top-up; rebuilt, round 1 rerun (see round 1 ticket, correction). `samples.py --hw-spectector` adds this run's votes on the Revizor control programs (`oracle/audit/inputs/pht_samples_round2.jsonl`).

## Answer (2026-12-11)

Report `oracle/audit/results/pht_round2/report.md`; disagreements read by hand in `disagreements.jsonl`.

- **Coverage:** Spectector judges 14 of 664 hardware programs (abstain share on `pairs_hw` 647/661 = 98%; prediction ≥ 30% holds). Co-adjudicated with Revizor: 12 programs.
- **Agreement: 7 of 12 (58%, 95% CI 33–83%), Cohen's kappa 0.06, AC1 0.29, Krippendorff's alpha 0.03.** Prediction ≥ 85% fails. 6 safe/safe, 1 leak/leak, 4 Revizor leak / Spectector safe, 1 Spectector leak / Revizor safe.
- **Disagreements (5):**
  - 4 × **tool blind spot**, all variants of one violation (group 195241). Upstream Spectector holds every initial register public. That is in its source, not configurable: `spectector_noninter.pl`, `rename_symspec` unifies the two runs' register maps ("all registers in initial configuration are implicitly low"); `--low` can only add public items. Revizor's inputs include registers, and this leak's speculative load address comes from initial `rcx`/`rdx`. Confirmed with a two-line probe: a register-indexed load under a mispredicted branch is "safe", the same with a memory-loaded index is "leak".
  - 1 × **genuine boundary case** (`shifted`, group 182312): `lfence` right before `jbe`; Spectector's 200-instruction window finds a memory-content leak three read-modify-writes deep that the i5 never shows (0/10). Pre-registered as the speculation-window difference.
- **Primary rule still REJECTED** (verified set 33 of 7,377, 0.4%); controls test passes (0 missed, 0 false leak). As the amendment stated, this voter could not pass the 10% test alone.
- **Consequence for the amendment's basis.** Item 3 said Spectector's SNI with no policy asks Revizor's question. It does not: upstream Spectector's secrets are memory only. On Revizor programs it is blind to register-rooted leaks, so its "safe" there is not evidence against Revizor's "leak", and the 6 safe/safe agreements are weaker than they look. Spectector/Revizor agreement on Revizor programs is therefore not a measure of either tool's error until registers can be made secret.

Next (needs its own amendment, round 3): a register-to-memory wrapper, so every input register except `r14` (sandbox base, fixed by Revizor) and `rsp` is loaded from a secret memory region at entry; validated first on the two probes and the round 1 controls; and a lossless rewrite of `lock` (no effect on single-threaded semantics) only if the fidelity check of the translation layer accepts it. Both raise coverage and remove the blind spot; neither is done here.
