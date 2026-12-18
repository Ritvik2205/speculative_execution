# F-2, 32-bit port of oracle/conformance/samples/v1_lfence.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# lfence after the bounds check. Haunted's decoder maps 0f ae /5 (lfence) to unsupported.
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    array1_size, %eax
    cmpl    %edi, %eax
    jbe     .Lout
    lfence
    leal    array1, %eax
    movzbl  (%eax,%edi), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
.Lout:
    ret
    .size   victim, .-victim
