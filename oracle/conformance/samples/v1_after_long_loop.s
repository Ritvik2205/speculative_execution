# L-2 v1_after_long_loop
# probe: gadget reached only after more steps than the step budget
    .text
    .globl  victim
victim:
    movl    $60000, %ecx
.Lspin:
    decl    %ecx
    jne     .Lspin
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
