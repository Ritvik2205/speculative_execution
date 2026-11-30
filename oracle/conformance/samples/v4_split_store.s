# V4-3 v4_split_store
# probe: store and load of different widths (two 4-byte stores, one 8-byte load)
# shape: ((uint32_t*)ptr_slow)[0] = x; ((uint32_t*)ptr_slow)[1] = x >> 32; idx = slot; ...
    .text
    .globl  victim
victim:
    movq    ptr_slow(%rip), %rax
    movl    %edi, (%rax)
    shrq    $32, %rdi
    movl    %edi, 4(%rax)
    movq    slot(%rip), %rcx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
