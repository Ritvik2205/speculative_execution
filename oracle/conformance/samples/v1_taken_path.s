# D-2 v1_taken_path
# probe: transmit on the taken target instead of the fall-through (F-1 is the fall-through twin)
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    ja      .Lbody
    ret
.Lbody:
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
