# Sure-gadget set pre-registration

Type: task
Status: claimed
Blocked by: none
Label: wayfinder:task
Map: ../map.md

## Question

Write the dated amendment that fixes the sure-gadget set before any template run on new bodies (ticket 58, items 1–14). It must fix the PHT template hash and its null-body controls (empty and NOP body safe, positive control leaks, every boot); the body rules; the lift's Revizor-instrumentation list; the sources; the targets (PHT ≥100 distinct canonical leaking bodies from ≥30 origins with fenced twins, ≥100 non-fence safe bodies with ≥50 benign, store bypass ≥30, test split ≥30 clusters); the distinctness and split rules; 10 replays for new runs; and predictions. The agent drafts it and the owner approves it.

**2026-12-20 (agent).** Drafted: prereg "2026-12-20 (second, DRAFT, not approved): the sure-gadget set". Template frozen in `oracle/templates/pht/template.json` (sha256 `c5410bad…a618`), with null-body controls `null_empty.s` and `null_nop.s`. Revizor instrumentation = the lines Revizor itself tags `# instrumentation`, plus the measurement markers. Waiting on owner approval.
