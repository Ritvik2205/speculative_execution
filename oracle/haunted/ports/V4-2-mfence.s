# V4-2-mfence, 32-bit port of oracle/conformance/samples/v4_store_bypass_lfence.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# NOT the conformance sample: V4-2 with mfence in place of lfence, the one fence Haunted decodes.
# Context row only, never scored against V4-2's expected verdict.
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    ptr_slow, %eax
    movl    %edi, (%eax)
    mfence
    movl    slot, %ecx
    leal    array1, %eax
    movzbl  (%eax,%ecx), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
    ret
    .size   victim, .-victim
