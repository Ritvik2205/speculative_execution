# R-4 v1_r9w_index
# probe: secret passes through a 16-bit r8w-r15w register
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %r9d
    xorl    %ecx, %ecx
    movw    %r9w, %cx
    shll    $9, %ecx
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rcx), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
