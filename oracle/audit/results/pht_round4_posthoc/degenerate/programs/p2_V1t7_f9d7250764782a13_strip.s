	.file	"gen_spec_p2_V1t7_f9d7250764782a13.c"
	.text
#APP
	.text
.globl gadget
.type gadget, @function
gadget:
movq %rsp, %r14
movq $65536, %rbp
movq %r14, 4000(%rbp)
movq $1048576, %rsp
movq $0, %rax
movq $0, %rbx
movq $0, %rcx
movq $0, %rdx
movq $0, %rsi
movq $0, %r8
movq $0, %r9
movq $0, %r10
movq $0, %r11
movq $0, %r12
movq $0, %r13
cmpq sz(%rip), %rdi
jae .Lgate_arch
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r9, %r11
movl	%eax, %r9d
movq	%r13, %rax
movl	%edx, %ecx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
movl	%esi, %r11d
cmpl	%r9d, %ebx
movq	%r11, %r13
cmpq	%rax, %r11
xorl	%r13d, %r11d
cmpl	$8, %ebx
lfence
movl	$15, %edx
movq	%rbp, %rdi
xorl	%r13d, %r13d
xorl	%r9d, %r9d
xorl	%ebx, %r13d
movl	$15, %eax
movl	$1, %edx
movq	%rbp, %r9
testq	%r15, %r15
orb	%cl, -8(%r15)
xorl	%r9d, %r9d
movq	%r11, %r13
movl	%eax, %eax
movb	$-9, (%r15)
movl	$15, %ecx
movl	$1, %edx
movq	%rbp, %r10
testq	%r15, %r15
movb	$64, (%r15)
movl	%ebx, %edx
movq	%rbp, %r8
xorl	%r13d, %r13d
xorl	%r9d, %r9d
xorl	%r12d, %esi
movl	%r11d, %eax
movl	$1, %edx
movq	%rbp, %rsi
testq	%r15, %r15
orb	%cl, -8(%r15)
movb	$-9, (%r15)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r9, %r11
movl	%eax, %r9d
movq	%r13, %rax
movl	%edx, %ecx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
movl	%esi, %r11d
cmpl	%r9d, %ebx
movq	%r11, %r13
cmpq	%rax, %r11
xorl	%r13d, %r11d
cmpl	$8, %ebx
lfence
movl	$15, %edx
movq	%rbp, %rdi
xorl	%r13d, %r13d
xorl	%r9d, %r9d
xorl	%ebx, %r13d
movl	$15, %eax
movl	$1, %edx
movq	%rbp, %r9
testq	%r15, %r15
orb	%cl, -8(%r15)
xorl	%r9d, %r9d
movq	%r11, %r13
movl	%eax, %eax
movb	$-9, (%r15)
movl	$15, %ecx
movl	$1, %edx
movq	%rbp, %r10
testq	%r15, %r15
movb	$64, (%r15)
movl	%ebx, %edx
movq	%rbp, %r8
xorl	%r13d, %r13d
xorl	%r9d, %r9d
xorl	%r12d, %esi
movl	%r11d, %eax
movl	$1, %edx
movq	%rbp, %rsi
testq	%r15, %r15
orb	%cl, -8(%r15)
movb	$-9, (%r15)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
