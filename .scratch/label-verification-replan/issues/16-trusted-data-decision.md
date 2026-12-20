# Which labelled data we trust

Type: grilling
Status: resolved
Blocked by: 13, 14, 35, 45
Label: wayfinder:grilling
Map: ../map.md

## Question

Which labelled data do we trust, under which agreement rule? Choose the final rule among the pre-registered ones given the audit results, define the verified dataset (per class, per tier, with flaky and broken handling), and decide what happens to disagreements (dropped, separate set, or reported).

Input (2026-11-29, from "Data lineage census"): no row of `v54_train`, `v54_test` or `v55_train` has a checked label, and the B1 headline accuracy is measured against assumed labels. The decision has to cover the corpus itself, not just the hardware and verifier pools. The verdicts from "Corpus label gate" are its main input.

Input (2026-12-08, from "Corpus label gate"): no corpus row (v54/v55/pairs-derived) has a verdict from any verifier for its own mechanism. Only 396 x86 windows are adjudicable, by Spectector alone; harness, Revizor and the emulator judge none. `-v 4` flags 18% of benign windows. Treat corpus labels as assumed: no tier, no audit rows. Verdicts in `oracle/corpus_gate/results/verdicts.jsonl`, keyed by sequence sha1.

## Grilling, round 1 (owner, 2026-12-20)

Owner accepted every recommendation. Ticket 13 (non-PHT round 1) is still running, so its per-class rows wait for its result; the policy below covers them.

1. **Rule of record for PHT:** prereg §5's fallback ("leak needs hardware, safe needs symbolic"). The primary rule is reported beside it as a comparison only.
2. **Headline verified PHT set:** the sceptical score (label source out of the quorum): 188 programs, 152 pairs, all hardware (`oracle/audit/results/pht_round6_posthoc/rescore.md`). The round 6 frozen set (546 programs, `oracle/audit/frozen/pht_r6/`) is reported beside it, with the reason for the gap.
3. **Tier B counts as trusted leak data.** It is named "verified model leak", never "leak", and carries the single-platform flag (one i5).
4. **Injected/generator PHT pairs:** a separate set, called "verifier-made, cross-checked by hardware". They are never verified and stay out of the verified headline. Their harness agreement (98.6%, 15 cores) is reported.
5. **v54/v55 corpus:** assumed labels, no tier, never trusted. Every number trained or tested on it (96.14%, the pair rows) is reported as an assumed-label result.
6. **Disagreements:** their own reported bucket, with counts and the post hoc categories from ticket 56. Never used for training or the verified evaluation, and never relabelled by hand reading.
7. **Flaky and broken:** flaky (any split at 10 replays) gets no label and is reported as a flake rate per class. Broken is excluded everywhere and counted. No exceptions.
8. **Tier C (single-verifier) policy:** kept and marked. It may be used in training only when the model is reported as "trained on tier C". It stays out of any verified evaluation. Counts per class come after ticket 13.
9. **Probe sets** (hard negatives, FastSpec sample): reported beside the verified set, never merged into it or into training.

Glossary: added assumed label, verifier-made label, sceptical score, probe set.

## Grilling, round 2 (owner, 2026-12-20)

Owner accepted every recommendation.

10. **Minimised cores follow the same rule:** the §5 fallback and the sceptical score. A core's label source is Revizor, so Revizor stays out of the quorum on the cores it produced. A core is a verified model leak only when Spectector and the harness lift both say model leak. A twin is verified safe only when Spectector says safe and Revizor is clean at 0/10.
11. **Pairs are split by the kind of safe side.** "Fence contrast" pairs (the safe side is the leak side plus a fence) are separate from non-fence pairs (masking, SLH, host code without the core). Any claim that a detector detects leaks is made only on the non-fence stratum. The fence stratum is reported as fence contrast. Today the non-fence stratum is at most 5 pairs (SLH hard negatives), and ticket 58 is the route to more.
12. **Programs vs windows:** no window inherits a program's label until ticket 58's window rule exists. Training on verified labels waits on ticket 58.
13. **One CPU:** every hardware-backed label carries the CPU model (i5-8300H, Coffee Lake) and the boot configuration. No claim reaches beyond "on this CPU" until the cross-CPU check runs.
14. **Resolved now.** When ticket 13 finishes, its per-class non-PHT table is filled in mechanically from rules 1–13. A new grilling happens only if a result breaks a rule.

Glossary: added fence contrast.

## Answer

Trusted data, decided by the owner 2026-12-20 (two grilling rounds above, items 1–14):
- **Rule.** Prereg §5's fallback, scored sceptically: the label source is left out of the quorum, and Revizor is out on its own minimised cores.
- **Headline set.** The trusted PHT set is the 188 hardware programs / 152 pairs: verified model leak (tier B, never "leak") plus verified safe. Round 6's frozen 546 is reported beside it.
- **Kept separate, never verified:**
  - verifier-made (injected) pairs;
  - disagreements;
  - flaky samples;
  - tier C, which may train only when marked;
  - probe sets.
- **Excluded:** broken samples.
- **Corpus.** v54/v55 labels are assumed labels with no tier; results on them are reported as assumed-label results.
- **Detection claims** are made only on non-fence pairs; fence pairs are reported as fence contrast.
- **No window labels** until the window rule (ticket 58) exists.
- **Scope.** Every hardware label is scoped to the i5-8300H.
- **Non-PHT classes.** Rows are filled in by these rules when ticket 13 finishes.

read_by: agent (Claude) wrote it; the owner decided every item.

**Revision (owner, 2026-12-20, from "Detector evaluation protocol" round 3).** Item 4 is revised. A template leak (tier A) stands on the harness alone, so who made the label does not matter for the leak side. The **308 injected leak sides** with a planted-pointer harness leak (round 4, 5/5 under that front end's own amendment) are template leaks, i.e. sure gadgets. They come from only **15 injected cores**, a caveat stated on every count. Their safe sides stay tier C (harness safe only; Spectector is out of the quorum as the label source), so the injected pairs stay unverified. Existing harness runs are accepted under their own amendment's replay count; new template runs use 10.
