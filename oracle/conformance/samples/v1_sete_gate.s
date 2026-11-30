# M-4 v1_sete_gate
# probe: set* result on the secret's data path (supported spelling)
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
    sete    %cl
    imull   %ecx, %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
