# A-1 v1_stride_4096
# probe: addresses Revizor masks: the secret only reaches address bits 12 and up
# shape: if (x < array1_size) temp &= array2[array1[x] * 4096];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $12, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
