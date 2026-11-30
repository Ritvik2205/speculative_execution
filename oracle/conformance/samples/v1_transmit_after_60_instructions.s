# L-4 v1_transmit_after_60_instructions
# probe: window units: transmit 60 instructions into the wrong path
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    movq    %r8, %r8
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
