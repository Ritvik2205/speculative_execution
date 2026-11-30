# R-2 v1_high_byte_index
# probe: secret passes from %ecx to %ch (high-byte register)
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %ecx
    shll    $8, %ecx
    movzbl  %ch, %ecx
    shll    $9, %ecx
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rcx), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
