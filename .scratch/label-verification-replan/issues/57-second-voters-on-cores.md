# Second voters on minimised cores

Type: task
Status: open
Blocked by: 54, 60
Label: wayfinder:task
Map: ../map.md

## Question

For each distinct core that "Minimise the V1 hardware violations into cores" produces (and its fenced twin), what do the second voters say: Spectector upstream with the existing rewrites (rounds 3–6) and the planted-pointer harness through the lift? An amendment must be written and approved before any verdict. It fixes the voters, the time limits, the rule (prereg §5 fallback), the cluster bootstrap by core, and predictions. The answer is a count of cores verified leak, with twins verified safe, per class and per kind of minimised region (conditional branch vs elsewhere). Plan of record 2026-12-18, Path B step 2.

Input (2026-12-20, from "Which labelled data we trust"): cores use the same rule, but Revizor is out of the quorum on the cores it produced. A core is verified model leak only if Spectector **and** the harness lift say model leak. A twin is verified safe only with Spectector safe and Revizor 0/10.

Input (2026-12-20, from "Detector evaluation protocol" round 2): the **primary voter** on cores is the harness. Lift each core into the PHT gadget template and run it there; a template leak is tier A on its own (prereg §2). Spectector is the second reading. Test the lift on the 5-group pilot's cores first, because it is the main engineering risk of Path B.
