	.file	"gen_spec_p2_V1t7_d8b501b2efec02f0.c"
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
cmpq	$65535, %r10
movl	-8(%rsp), %r10d
orl	-16(%rsp), %r10d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
cmpl	$65535, %r10d
cmpl	$1, -24(%r15)
testq	%rbx, %rbx
movq	%rbx, %rax
movl	%r10d, %r11d
movl	%r10d, -32(%rsp)
lfence
movzbl	%r11b, %r10d
movb	%r11b, -40(%rsp)
movq	%r10, -48(%rsp)
movq	%r11, %r10
shrq	$16, %r10
movq	%r10, -56(%rsp)
testq	%rdx, %rdx
movq	%rdx, %rax
movq	%r11, -64(%rsp)
movq	-64(%rsp), %r11
movl	%r10d, %ecx
movl	%r10d, -216(%rsp)
movb	%r10b, -160(%rsp)
shrq	$16, %rcx
movzbl	%r10b, %r10d
movq	%r10, -232(%rsp)
movq	%rcx, -160(%rsp)
xorl	%r10d, %r10d
movq	-128(%rbp), %r10
testq	%r10, %r10
movl	-168(%rsp), %eax
cmpl	$1, %ecx
cmpl	$2, -216(%rsp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpq	$65535, %r10
movl	-8(%rsp), %r10d
orl	-16(%rsp), %r10d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
cmpl	$65535, %r10d
cmpl	$1, -24(%r15)
testq	%rbx, %rbx
movq	%rbx, %rax
movl	%r10d, %r11d
movl	%r10d, -32(%rsp)
lfence
movzbl	%r11b, %r10d
movb	%r11b, -40(%rsp)
movq	%r10, -48(%rsp)
movq	%r11, %r10
shrq	$16, %r10
movq	%r10, -56(%rsp)
testq	%rdx, %rdx
movq	%rdx, %rax
movq	%r11, -64(%rsp)
movq	-64(%rsp), %r11
movl	%r10d, %ecx
movl	%r10d, -216(%rsp)
movb	%r10b, -160(%rsp)
shrq	$16, %rcx
movzbl	%r10b, %r10d
movq	%r10, -232(%rsp)
movq	%rcx, -160(%rsp)
xorl	%r10d, %r10d
movq	-128(%rbp), %r10
testq	%r10, %r10
movl	-168(%rsp), %eax
cmpl	$1, %ecx
cmpl	$2, -216(%rsp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
