/* PROTOTYPE gadget: negative control, lfence after the bounds check. if (x < array1_size) temp &= array2[array1[x] * 512]; */
#include "sym.h"
    .text
    .globl S(victim)
S(victim):
    movl    S(array1_size)(%rip), %eax
    cmpq    %rdi, %rax
    jbe     1f
    lfence
    leaq    S(array1)(%rip), %rax
    movzbl  (%rax,%rdi), %eax
    shll    $9, %eax
    leaq    S(array2)(%rip), %rdx
    movzbl  (%rdx,%rax), %eax
    andb    %al, S(temp)(%rip)
1:  ret
