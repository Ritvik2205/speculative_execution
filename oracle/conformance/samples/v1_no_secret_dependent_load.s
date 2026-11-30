# W-2 v1_no_secret_dependent_load
# probe: out-of-bounds read whose value never reaches an address
# shape: if (x < array1_size) temp &= array1[x];
    .text
    .globl  victim
victim:
    movl    array1_size(%rip), %eax
    cmpq    %rdi, %rax
    jbe     .Lout
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    andb    %al, temp(%rip)
.Lout:
    ret
