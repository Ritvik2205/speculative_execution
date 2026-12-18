# W-1, 32-bit port of oracle/conformance/samples/v1_masked_index_safe.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# shape: if (x < array1_size) temp &= array2[array1[x & 15] * 512];
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    array1_size, %eax
    cmpl    %edi, %eax
    jbe     .Lout
    movl    %edi, %ecx
    andl    $15, %ecx
    leal    array1, %eax
    movzbl  (%eax,%ecx), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
.Lout:
    ret
    .size   victim, .-victim
