# Detectors on verified versus assumed labels

Type: task
Status: claimed (answered except FastSpec, which needs the owner's go-ahead)
Blocked by: none (frozen set at oracle/audit/frozen/pht_r6, 2026-12-18)
Label: wayfinder:task
Map: ../map.md

## Question

Do existing detectors rank or score differently on the frozen PHT verified set than on the same items under their assumed labels? Score the opcode-bag baseline, the graph model (GINE), FastSpec's released model and the interior-fence rule on (a) the verified PHT pairs and (b) the same items with assumed labels; report pair accuracy, intervals clustered by gadget core, and the trivial baselines. The verified set is never used for training or model selection. No new detector models. Feeds "Evaluation protocol" and "Trusted-data decision". Plan of record 2026-12-18, Path A step 3.

## Answer (2026-12-18, partial: FastSpec not run)

`eval/verified/detectors.py` → `eval/verified/DETECTORS.md`, `detectors.jsonl`. Scoring only; nothing trained or selected on the verified set. read_by: agent (Claude); not yet reviewed by a person.

- **Verified and assumed labels coincide on every verified item** (558 leak sides verified leak, 307 safe verified safe, 0 flips). On the verified pairs, pair accuracy under verified and under assumed labels is the same number by construction, for every detector. The real question is selection.
- **Selection is by pair kind only.** Verified pairs are exclusively fence-type: hw `twin` 73 and `fence_all` 72 (0 of 228 `shifted`, 0 of 14 `entry`), injected `fence` 23 (0 `inject`, 0 `reorder`), injected2 `barrier` 88 (0 `decoy`, 0 `reorder`), plus 7 counterfactual/nofence pairs.
- **That makes verified pairs look easier:** hw variants, verified vs unverified: interior-fence rule 1.000 vs 0.987; "shorter" 0.748 vs 0.641; GINE v57_plain 0.853 vs 0.696.
- **Kind-matched, no difference:** within each kind, verified and unverified pairs score the same for every detector (cluster-bootstrap intervals overlap in every cell). The verifiers are not picking easier items within a kind; they confirm only fence-type contrasts.
- **Detector notes, with the same caveats on both label sets:**
  - The interior-fence rule wins wherever a fence separates the pair, and is exactly 0.5 elsewhere.
  - The opcode GBM is all ties (0.500) on hw variants and inverted on injected `fence` pairs (0.000).
  - GINE v57 is inverted on injected `fence` pairs (0.000, the fenced twin scored leakier).
  - Only the v2 arms trained on injected2 do well on injected2 (0.95); they are scored on val/test only (764 of 2,556 pairs).
  - GINE scores exist only for pool 1 hardware pairs (287 of 698) and injected / injected2 val+test, so pool2 overlap with v57 training does not touch the GINE rows.
  - v2_plain duplicates v57_plain (scores equal within 1e-11) and is dropped.
- **Clusters are few:** verified hw variants come from 29 violations (GINE-scored 12), verified injected from 10 cores, injected2 from 11 (GINE-scored 6).
- **Implication for "Evaluation protocol" / "Trusted-data decision":** the frozen verified PHT set can only evaluate fence-contrast detection, which a one-line rule already solves (1.000). It cannot score the cases where detectors differ (`shifted`, reorder, inject, decoy), because no verifier confirms them. A verified-label evaluation needs verified non-fence contrasts (Path B cores, or verifier coverage of `shifted`/reorder) before it can separate detectors.
- **Not done:** FastSpec's released model (TF1 BERT checkpoint in `oracle/build/ext/fastspec/`). Running it is third-party code and needs the owner's go-ahead; the config mismatch (checkpoint names 8 encoder layers, config says 3) is still open (pair-headline ticket 04).
