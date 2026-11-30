# R-3 v1_truncated_index_safe
# probe: width semantics: zero-extension makes the index constant
# shape: if (x < array1_size) temp &= array2[array1[(uint8_t)x >> 8] * 512];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    movzbl  %dil, %ecx
    shrl    $8, %ecx
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
