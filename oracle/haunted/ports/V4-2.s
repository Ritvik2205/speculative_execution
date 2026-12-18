# V4-2, 32-bit port of oracle/conformance/samples/v4_store_bypass_lfence.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# V4-1 with lfence after the store. Haunted's decoder maps 0f ae /5 (lfence) to unsupported.
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    ptr_slow, %eax
    movl    %edi, (%eax)
    lfence
    movl    slot, %ecx
    leal    array1, %eax
    movzbl  (%eax,%ecx), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
    ret
    .size   victim, .-victim
