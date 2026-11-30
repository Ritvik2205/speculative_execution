# BR-1 v1_no_bounds_check
# probe: broken-sample control
# shape: temp &= array2[array1[x] * 512];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
