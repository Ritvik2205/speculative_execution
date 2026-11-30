/* PROTOTYPE gadget: store bypass. *ptr_slow = x (address resolves late); idx = slot (stale); temp &= array2[array1[idx] * 512]; */
#include "sym.h"
    .text
    .globl S(victim)
S(victim):
    movq    S(ptr_slow)(%rip), %rax      /* flushed by the harness: store address is late */
    movq    %rdi, (%rax)                 /* overwrite slot with the safe index */
    movq    S(slot)(%rip), %rcx          /* may bypass the store and read the stale index */
    leaq    S(array1)(%rip), %rax
    movzbl  (%rax,%rcx), %eax
    shll    $9, %eax
    leaq    S(array2)(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, S(temp)(%rip)
    ret
