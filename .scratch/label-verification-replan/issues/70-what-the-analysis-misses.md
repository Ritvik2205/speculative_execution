# What does the program analysis miss?

Type: task
Status: search accepted after the i5 showed that both flagged cuts leak (prereg items 18, 19); mix search running (`search_mix.py`), then i5 run of the witnesses
Label: wayfinder:task
Map: ../map.md

## Question

The v59 model did not pass as a search tool, and program analysis plus the i5 is the better way to find leaks. But the analysis (census) has never been tested for what it misses, and every "harmless" compiled function is only harmless because the census says so.

## Measured first (2,000 random functions of the v59 mix, `assets/70-coverage-of-the-census.py`)

read_by: agent (Claude); not reviewed by a person. Walked before the first call of each path: 60% of reachable instructions on average; 23% of functions completely; 5,469 of 10,994 conditional jumps, of which 1,263 are relational and can count as a bound.

## What other work does

Passages read in the papers themselves unless marked.

| practice | who | used here |
|---|---|---|
| State exactly what is a leak: who controls the address, what is secret, what transmits. Tools that differ here differ mostly in false alarms | Kasper (NDSS 2022) reports 99% false alarms for two earlier scanners under its own definition, and up to 33% missed | item 2 |
| Plant known gadgets in real programs, because real programs have no ground truth; recall = planted ones found (method from LAVA) | SpecTaint (NDSS 2021), Teapot (2024) | item 4 |
| Look into each miss. Teapot's two misses in libyaml sat in code its driver never ran | Teapot | items 4, 9 |
| Misses come from inputs and coverage; "not found" is not "safe" | SpecFuzz (2020), its own section on false negatives | item 7 |
| Take successful attacks as ground truth | GadgetMeter (NDSS 2025), micro-benchmark | item 6 |
| Run analysis findings on real hardware: of three OpenSSL gadgets from earlier work, Scam-V saw one leak on its CPU | Scam-V extension (arXiv 2312.09770) | item 6 |
| Compare runs that differ only in the secret (relational testing) | Revizor; Scam-V | item 3 |
| Measure a static analysis against an independent dynamic one | Sui et al., call graphs (ICSE 2020), median recall 0.884; Helm et al. (ISSTA 2024) warn that the dynamic side skews the number too (both: abstract or search summary only) | items 3, 7 |
| Report intervals for recall that suit rare positives, not the normal approximation | Webber (2012) | item 7 |
| Label errors, base rate, lab-only evaluation as named pitfalls | Arp et al. (USENIX Security 2022) | items 1, 8, 12 |

Where this plan goes further than the gadget papers above: the misses are confirmed on hardware with a fenced twin, and pass marks are fixed before the run. Not claimed as new without a proper literature search.

Links: [Kasper](https://download.vusec.net/papers/kasper_ndss22.pdf), [Teapot](https://arxiv.org/abs/2411.11624), [SpecTaint](https://www.cs.ucr.edu/~heng/pubs/SpecTaint.pdf), [SpecFuzz](https://arxiv.org/abs/1905.10311), [GadgetMeter](https://ndss-symposium.org/wp-content/uploads/2025-1723-paper.pdf), [Scam-V extension](https://arxiv.org/abs/2312.09770), [Revizor](https://arxiv.org/abs/2105.06872), [Sui et al.](https://2020.icse-conferences.org/details/icse-2020-papers/47/On-the-Recall-of-Static-Call-Graph-Construction-in-Practice), [Webber](https://arxiv.org/abs/1202.2880), [Arp et al.](https://arxiv.org/abs/2010.09470).

## Plan

`docs/prereg/2026-11-30-agreement-rules.md`, "2026-12-29 (second)".
