# x86 benign body set

Type: task
Status: open
Blocked by: 59
Label: wayfinder:task
Map: ../map.md

## Question

Build verified-safe benign bodies of kind (c): compile the pre-registered list of open-source C projects (fixed with hashes in the sure-gadget amendment) with gcc and clang at -O0/-O2 (`githubCrawl/compile_to_asm.py` tooling, cluster for volume), extract functions that fit the PHT body rules, lift them into the template, and keep those that are template safe (no recovery, controls pass) and Spectector safe. Report yield per project, compiler and level. Target ≥50 benign of the ≥100 non-fence safe bodies.
