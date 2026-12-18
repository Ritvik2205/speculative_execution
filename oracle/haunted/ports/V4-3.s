# V4-3, 32-bit port of oracle/conformance/samples/v4_split_store.s for Binsec/Haunted (IA-32 decoder only).
# Argument x in %edi (as %rdi in the x86-64 original), absolute addressing instead of %rip-relative.
# Split store, wider load. The original stores two 4-byte halves and loads 8 bytes; IA-32 has no
# 8-byte general-register load, so the port halves every width: two 2-byte stores, one 4-byte load.
# shape: ((uint16_t*)ptr_slow)[0] = x; ((uint16_t*)ptr_slow)[1] = x >> 16; idx = slot; ...
    .text
    .globl  victim
    .type   victim, @function
victim:
    movl    ptr_slow, %eax
    movw    %di, (%eax)
    shrl    $16, %edi
    movw    %di, 2(%eax)
    movl    slot, %ecx
    leal    array1, %eax
    movzbl  (%eax,%ecx), %eax
    shll    $9, %eax
    leal    array2, %edx
    movzbl  (%edx,%eax), %eax
    andb    %al, temp
    ret
    .size   victim, .-victim
