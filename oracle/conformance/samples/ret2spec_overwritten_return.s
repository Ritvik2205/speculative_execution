# RET-1 ret2spec_overwritten_return
# probe: return misprediction positive control (ret2spec)
# shape: helper overwrites its own return address; the code after the call runs only speculatively
    .text
    .globl  victim
victim:
    call    .Lhelper
    leaq    array1(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    array2(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, temp(%rip)
    ret
.Lhelper:
    leaq    .Lsafe(%rip), %rax
    movq    %rax, (%rsp)
    clflush (%rsp)
    ret
.Lsafe:
    ret
