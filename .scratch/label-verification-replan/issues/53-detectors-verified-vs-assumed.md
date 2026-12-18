# Detectors on verified versus assumed labels

Type: task
Status: open
Blocked by: none (frozen set at oracle/audit/frozen/pht_r6, 2026-12-18)
Label: wayfinder:task
Map: ../map.md

## Question

Do existing detectors rank or score differently on the frozen PHT verified set than on the same items under their assumed labels? Score the opcode-bag baseline, the graph model (GINE), FastSpec's released model and the interior-fence rule on (a) the verified PHT pairs and (b) the same items with assumed labels; report pair accuracy, intervals clustered by gadget core, and the trivial baselines. The verified set is never used for training or model selection. No new detector models. Feeds "Evaluation protocol" and "Trusted-data decision". Plan of record 2026-12-18, Path A step 3.
