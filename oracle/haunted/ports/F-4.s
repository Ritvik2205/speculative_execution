# F-4, 32-bit port of oracle/conformance/samples/v1_mfence.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# mfence after the bounds check (the one fence Haunted decodes).
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    array1_size, %eax
    cmpl    %edi, %eax
    jbe     .Lout
    mfence
    leal    array1, %eax
    movzbl  (%eax,%edi), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
.Lout:
    ret
    .size   victim, .-victim
