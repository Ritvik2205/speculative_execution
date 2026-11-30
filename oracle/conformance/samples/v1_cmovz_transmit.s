# M-2 v1_cmovz_transmit
# probe: secret moved by cmov (cmovz alias, absent from Spectector's table)
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    xorl    %ecx, %ecx
    cmpl    %ecx, %ecx
    cmovz   %rax, %rcx
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rcx), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
