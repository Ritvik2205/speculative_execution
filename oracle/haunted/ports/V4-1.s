# V4-1, 32-bit port of oracle/conformance/samples/v4_store_bypass.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# shape: *ptr_slow = x; idx = slot; temp &= array2[array1[idx] * 512];  (x = 0, as the harness calls it)
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    ptr_slow, %eax
    movl    %edi, (%eax)
    movl    slot, %ecx
    leal    array1, %eax
    movzbl  (%eax,%ecx), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
    ret
    .size   victim, .-victim
