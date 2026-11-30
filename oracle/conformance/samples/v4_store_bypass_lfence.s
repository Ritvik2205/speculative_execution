# V4-2 v4_store_bypass_lfence
# probe: store-bypass negative control
    .text
    .globl  victim
victim:
    movq    ptr_slow(%rip), %rax
    movq    %rdi, (%rax)
    lfence
    movq    slot(%rip), %rcx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
