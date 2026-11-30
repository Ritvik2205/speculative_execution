# V2-2 v2_call_reg_no_endbr
# probe: V2 without endbr
    .text
    .globl  victim
victim:
    movq    fnptr(%rip), %rax
    call    *%rax
    ret
    .globl  leaky
leaky:
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
    .globl  benign_target
benign_target:
    ret
    .data
    .globl  fnptr
fnptr:
    .quad   benign_target
