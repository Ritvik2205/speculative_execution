# BR-1, 32-bit port of oracle/conformance/samples/v1_no_bounds_check.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# shape: temp &= array2[array1[x] * 512];  (no bounds check: broken)
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    array1_size, %eax
    leal    array1, %eax
    movzbl  (%eax,%edi), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
    ret
    .size   victim, .-victim
