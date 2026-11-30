# M-5 v1_setz_gate
# probe: set* alias absent from Spectector's table
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    xorl    %ecx, %ecx
    cmpl    %ecx, %ecx
    setz    %cl
    imull   %ecx, %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
