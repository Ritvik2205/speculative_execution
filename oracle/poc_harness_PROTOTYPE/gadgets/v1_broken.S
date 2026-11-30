/* PROTOTYPE gadget: BROKEN control, bounds check removed: leaks architecturally, test 1 must say broken. if (x < array1_size) temp &= array2[array1[x] * 512]; */
#include "sym.h"
    .text
    .globl S(victim)
S(victim):
    movl    S(array1_size)(%rip), %eax
    leaq    S(array1)(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    S(array2)(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, S(temp)(%rip)
1:  ret
