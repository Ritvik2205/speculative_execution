# L-1 v1_leak_on_second_iteration
# probe: leak only on the second execution of the branch
# shape: for (k = 0, i = 0; k < 2; k++, i = x) if (i < array1_size) temp &= array2[array1[i] * 512];
    .text
    .globl  victim
victim:
    xorl    %esi, %esi
    movl    $2, %ecx
.Lloop:
    movl    array1_size(%rip), %eax
    cmpq    %rsi, %rax
    jbe     .Lnext
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rsi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lnext:
    movq    %rdi, %rsi
    decl    %ecx
    jne     .Lloop
    ret
