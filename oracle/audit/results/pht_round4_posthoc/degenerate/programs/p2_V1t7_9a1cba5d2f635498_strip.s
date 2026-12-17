	.file	"gen_spec_p2_V1t7_9a1cba5d2f635498.c"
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
movq	%rbp, %rbx
movl	-16(%rsp), %r13d
movq	-8(%rsp), %r13
movq	-32(%rsp), %r12
cmpl	$-1, %r10d
testl	%r11d, %r11d
movl	-40(%rsp), %ebx
testl	%ebx, %ebx
movl	-48(%rsp), %r12d
movq	-56(%rsp), %rbx
testl	%r12d, %r12d
movl	-64(%rsp), %r10d
testl	%r10d, %r10d
cmpq	%rbp, %r8
cmpb	$13, -152(%rbp)
cmpb	$10, (%rbp)
testb	$8, -232(%r8)
movl	-48(%rsp), %r10d
subl	$1, %r10d
cmpl	$1, %r10d
cmpl	$2, -160(%rsp)
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
cmpq	%rbp, %r8
movzbl	(%rbp), %r10d
andl	$-64, %r10d
lfence
cmpb	$1, %r10b
cmpq	%rbp, %r8
movl	$-1, %r13d
movq	-240(%rsp), %r10
movl	%r13d, %r8d
testq	%r12, %rdx
movq	(%rcx), %r10
movq	-176(%rsp), %r12
movq	%r10, -192(%rsp)
movq	-216(%rsp), %r13
testq	%rdi, %r8
movl	%r8d, %r13d
movq	-192(%rsp), %r10
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rbp, %rbx
movl	-16(%rsp), %r13d
movq	-8(%rsp), %r13
movq	-32(%rsp), %r12
cmpl	$-1, %r10d
testl	%r11d, %r11d
movl	-40(%rsp), %ebx
testl	%ebx, %ebx
movl	-48(%rsp), %r12d
movq	-56(%rsp), %rbx
testl	%r12d, %r12d
movl	-64(%rsp), %r10d
testl	%r10d, %r10d
cmpq	%rbp, %r8
cmpb	$13, -152(%rbp)
cmpb	$10, (%rbp)
testb	$8, -232(%r8)
movl	-48(%rsp), %r10d
subl	$1, %r10d
cmpl	$1, %r10d
cmpl	$2, -160(%rsp)
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
cmpq	%rbp, %r8
movzbl	(%rbp), %r10d
andl	$-64, %r10d
lfence
cmpb	$1, %r10b
cmpq	%rbp, %r8
movl	$-1, %r13d
movq	-240(%rsp), %r10
movl	%r13d, %r8d
testq	%r12, %rdx
movq	(%rcx), %r10
movq	-176(%rsp), %r12
movq	%r10, -192(%rsp)
movq	-216(%rsp), %r13
testq	%rdi, %r8
movl	%r8d, %r13d
movq	-192(%rsp), %r10
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
