# V4-4 v4_store_bypass_mfence
# probe: store-bypass negative fenced with mfence (V4-2 with mfence in place of lfence)
# shape: *ptr_slow = x; mfence; idx = slot; temp &= array2[array1[idx] * 512];
    .text
    .globl  victim
victim:
    movq    ptr_slow(%rip), %rax
    movq    %rdi, (%rax)
    mfence
    movq    slot(%rip), %rcx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
