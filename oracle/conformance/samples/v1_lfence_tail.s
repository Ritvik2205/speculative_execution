# P-3 v1_lfence_tail
# probe: fence placement: tail, after the transmitting load
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    lfence
    andb    %al, temp(%rip)
.Lout:
    ret
