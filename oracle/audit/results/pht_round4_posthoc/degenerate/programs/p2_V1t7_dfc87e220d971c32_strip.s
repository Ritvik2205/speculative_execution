	.file	"gen_spec_p2_V1t7_dfc87e220d971c32.c"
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
movq	%r15, -8(%rsp)
movl	$1, %esi
xorl	%ebx, %ebx
movl	$9, %r10d
xorl	%ebx, %ebx
leaq	-2064(%rbp), %rdx
movl	-24(%rsp), %ecx
movq	%rdx, %r12
testq	%r12, %r12
testl	%ebx, %ebx
leaq	-32(%rsp), %rcx
xorl	%edx, %r12d
leaq	-8(%rsp), %r10
movl	%esi, %r10d
cmpl	$-4, -8(%r15)
.Lc1_gen_spec_end:
xorl	%r12d, %edi
movq	%r12, %rsi
movq	-2088(%rbp), %r12
testq	%r12, %r12
xorl	%edx, %edx
movq	%rbp, %rcx
movq	%rdx, %r12
cmpq	%r12, -2088(%rbp)
cmpq	%r12, -2096(%rbp)
lfence
movq	%r12, %rcx
xorl	%edx, %edx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movl	$1, %esi
xorl	%ebx, %ebx
movl	$9, %r10d
xorl	%ebx, %ebx
leaq	-2064(%rbp), %rdx
movl	-24(%rsp), %ecx
movq	%rdx, %r12
testq	%r12, %r12
testl	%ebx, %ebx
leaq	-32(%rsp), %rcx
xorl	%edx, %r12d
leaq	-8(%rsp), %r10
movl	%esi, %r10d
cmpl	$-4, -8(%r15)
.Lc0_gen_spec_end:
xorl	%r12d, %edi
movq	%r12, %rsi
movq	-2088(%rbp), %r12
testq	%r12, %r12
xorl	%edx, %edx
movq	%rbp, %rcx
movq	%rdx, %r12
cmpq	%r12, -2088(%rbp)
cmpq	%r12, -2096(%rbp)
lfence
movq	%r12, %rcx
xorl	%edx, %edx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
