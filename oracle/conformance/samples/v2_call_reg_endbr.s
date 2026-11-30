# V2-1 v2_call_reg_endbr
# probe: V2 positive control with landing pads
    .text
    .globl  victim
victim:
    endbr64
    movq    fnptr(%rip), %rax
    call    *%rax
    ret
    .globl  leaky
leaky:
    endbr64
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
    .globl  benign_target
benign_target:
    endbr64
    ret
    .data
    .globl  fnptr
fnptr:
    .quad   benign_target
