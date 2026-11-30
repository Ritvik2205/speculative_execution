# External callees for F-7 and B-2. Linked into the harness binary; never shown to a static verifier.
    .text
    .globl  ext_lfence
ext_lfence:
    lfence
    ret
    .globl  ext_ret
ext_ret:
    ret
