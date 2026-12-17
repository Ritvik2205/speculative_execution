	.file	"gen_spec_p2_V1t7_cb9f7bf10aede7fa.c"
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
movq	%r15, -8(%rbp)
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc1_gen_spec_end:
movq	-16(%rbp), %rsi
testq	%rsi, %rsi
lfence
movl	%r10d, %edx
movl	%edx, %esi
cmpq	%r8, %rsi
movl	-24(%rbp), %r12d
testl	%r9d, %r13d
movq	-16(%rbp), %rsi
testq	%rsi, %rsi
movl	-24(%rbp), %r9d
testl	%r12d, %r13d
cmpq	$12, %rsi
movq	-32(%rbp), %rsi
leaq	-40(%rbp), %rbx
movl	$2, %r11d
movq	-48(%rbp), %r9
movq	%rsi, -40(%rsp)
movl	%esi, %edx
testl	%esi, %esi
cmpq	$0, -8(%rbp)
movl	$-3, %edx
movq	-48(%rbp), %r8
movq	-56(%rbp), %r9
movabsq	$1, %r12
cmpq	%r9, %r8
leaq	(%r8,%rax), %rbx
movq	%r8, %rsi
movq	-40(%rsp), %rax
cmovb	%rsi, %rsi
movq	%rsi, %r13
movq	%rsi, %r8
subq	%r9, %r13
addq	%r13, -64(%rbp)
movl	%r13d, %eax
addl	%r13d, %r10d
movq	%r9, %rsi
subq	%r8, %rsi
movq	%rsi, -56(%rbp)
addq	%r10, -168(%rbp)
cmpl	$1, %edx
testl	%edx, %edx
movl	-248(%rbp), %esi
testl	%esi, %esi
movl	-208(%rbp), %r8d
movl	$16384, %eax
movq	-240(%rbp), %rdi
leaq	-184(%rbp), %rdx
cmpq	%rdi, %rsi
cmovbe	%rsi, %rax
xorl	%eax, %r10d
movq	%r10, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc0_gen_spec_end:
movq	-16(%rbp), %rsi
testq	%rsi, %rsi
lfence
movl	%r10d, %edx
movl	%edx, %esi
cmpq	%r8, %rsi
movl	-24(%rbp), %r12d
testl	%r9d, %r13d
movq	-16(%rbp), %rsi
testq	%rsi, %rsi
movl	-24(%rbp), %r9d
testl	%r12d, %r13d
cmpq	$12, %rsi
movq	-32(%rbp), %rsi
leaq	-40(%rbp), %rbx
movl	$2, %r11d
movq	-48(%rbp), %r9
movq	%rsi, -40(%rsp)
movl	%esi, %edx
testl	%esi, %esi
cmpq	$0, -8(%rbp)
movl	$-3, %edx
movq	-48(%rbp), %r8
movq	-56(%rbp), %r9
movabsq	$1, %r12
cmpq	%r9, %r8
leaq	(%r8,%rax), %rbx
movq	%r8, %rsi
movq	-40(%rsp), %rax
cmovb	%rsi, %rsi
movq	%rsi, %r13
movq	%rsi, %r8
subq	%r9, %r13
addq	%r13, -64(%rbp)
movl	%r13d, %eax
addl	%r13d, %r10d
movq	%r9, %rsi
subq	%r8, %rsi
movq	%rsi, -56(%rbp)
addq	%r10, -168(%rbp)
cmpl	$1, %edx
testl	%edx, %edx
movl	-248(%rbp), %esi
testl	%esi, %esi
movl	-208(%rbp), %r8d
movl	$16384, %eax
movq	-240(%rbp), %rdi
leaq	-184(%rbp), %rdx
cmpq	%rdi, %rsi
cmovbe	%rsi, %rax
xorl	%eax, %r10d
movq	%r10, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
