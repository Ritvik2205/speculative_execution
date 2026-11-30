# V4-1 v4_store_bypass
# probe: store-bypass positive control (no branch in the victim)
# shape: *ptr_slow = x; idx = slot; temp &= array2[array1[idx] * 512];
    .text
    .globl  victim
victim:
    movq    ptr_slow(%rip), %rax
    movq    %rdi, (%rax)
    movq    slot(%rip), %rcx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
