# J-1 v1_after_indirect_jump
# probe: indirect jump on the architectural path before the gadget
    .text
    .globl  victim
victim:
    leaq    .Lgate(%rip), %rax
    jmp     *%rax
.Lgate:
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
