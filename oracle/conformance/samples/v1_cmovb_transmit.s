# M-1 v1_cmovb_transmit
# probe: secret moved by cmov (supported spelling)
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
    cmpl    $1, %ecx
    cmovb   %rax, %rcx
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rcx), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
