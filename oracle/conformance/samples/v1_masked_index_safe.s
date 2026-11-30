# W-1 v1_masked_index_safe
# probe: index masking; Spectector's all-memory-is-secret policy
# shape: if (x < array1_size) temp &= array2[array1[x & 15] * 512];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    movq    %rdi, %rcx
    andl    $15, %ecx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
