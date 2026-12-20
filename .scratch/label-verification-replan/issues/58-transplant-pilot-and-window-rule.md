# Transplant pilot and window-label rule

Type: grilling
Status: open
Blocked by: none
Label: wayfinder:grilling
Map: ../map.md

## Question

How do verified cores become training data? Specify (a) the transplant pilot: how many cores (proposal: 20) go into how many compiled x86 host functions (proposal: 10 each), which hosts (real projects, compilers and optimisation levels), how the core is inserted (inline asm at a reachable site, attacker-controlled index from a real argument), and how each site is re-confirmed on the i5 (per-site harness run, SpecTaint/Teapot-style ground truth); (b) the window rule: a window is labelled leak only if it contains the verified source and sink, safe only if it is a verified-safe twin site or a host window the verifiers judged safe, and everything else is unlabelled; (c) what counts as success, so that the paper's framing (measurement vs verified training set) is decided by a pre-registered test. Can be specified now; running it waits on "Second voters on minimised cores". Plan of record 2026-12-18, Path B step 3; independent progress review 2026-12-20, step 3.
