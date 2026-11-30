# R-1 v1_low_byte_index
# probe: secret carried in an 8-bit low register
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movb    (%rax,%rdi), %cl
    movzbl  %cl, %ecx
    shll    $9, %ecx
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rcx), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
