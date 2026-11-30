# Z-1 v1_nonlinear_guard
# probe: candidate for a solver 'unknown' (non-linear path condition)
# shape: if (x < array1_size) if ((x*x*x - x) % 2 == 0) temp &= array2[array1[x] * 512];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    movq    %rdi, %rcx
    imulq   %rdi, %rcx
    imulq   %rdi, %rcx
    subq    %rdi, %rcx
    movq    %rcx, %rsi
    shrq    $1, %rsi
    shlq    $1, %rsi
    cmpq    %rsi, %rcx
    jne     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
