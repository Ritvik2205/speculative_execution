	.file	"gen_spec_p2_V1t7_3147b864b1a263b0.c"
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
movq	%rbp, %rdi
movl	-8(%rsp), %r13d
movq	-24(%rsp), %r13
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
movq	-32(%rsp), %rbx
cmpl	$-1, %edx
testl	%ecx, %ecx
movl	-40(%rsp), %edi
testl	%edi, %edi
movl	-48(%rsp), %ebx
movq	-56(%rsp), %rdi
testl	%ebx, %ebx
movl	-64(%rsp), %edx
testl	%edx, %edx
cmpq	%rbp, %r8
cmpb	$13, -184(%rbp)
cmpb	$10, (%rbp)
testb	$8, -200(%r12)
movl	-48(%rsp), %edx
subl	$1, %edx
cmpl	$1, %edx
cmpl	$2, -160(%rsp)
lfence
cmpq	%rbp, %r8
movzbl	(%rbp), %edx
andl	$-64, %edx
cmpb	$32, %dl
cmpq	%rbp, %r8
movl	$-1, %r13d
movq	-128(%rsp), %rdi
movl	%r13d, %r8d
testq	%r13, %r9
movq	(%rbx), %rdx
movq	-232(%rsp), %rbx
movq	%rdx, -160(%rsp)
movq	-192(%rsp), %rbx
testq	%rdi, %rsi
movl	%r8d, %r13d
movq	-176(%rsp), %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rbp, %rdi
movl	-8(%rsp), %r13d
movq	-24(%rsp), %r13
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
movq	-32(%rsp), %rbx
cmpl	$-1, %edx
testl	%ecx, %ecx
movl	-40(%rsp), %edi
testl	%edi, %edi
movl	-48(%rsp), %ebx
movq	-56(%rsp), %rdi
testl	%ebx, %ebx
movl	-64(%rsp), %edx
testl	%edx, %edx
cmpq	%rbp, %r8
cmpb	$13, -184(%rbp)
cmpb	$10, (%rbp)
testb	$8, -200(%r12)
movl	-48(%rsp), %edx
subl	$1, %edx
cmpl	$1, %edx
cmpl	$2, -160(%rsp)
lfence
cmpq	%rbp, %r8
movzbl	(%rbp), %edx
andl	$-64, %edx
cmpb	$32, %dl
cmpq	%rbp, %r8
movl	$-1, %r13d
movq	-128(%rsp), %rdi
movl	%r13d, %r8d
testq	%r13, %r9
movq	(%rbx), %rdx
movq	-232(%rsp), %rbx
movq	%rdx, -160(%rsp)
movq	-192(%rsp), %rbx
testq	%rdi, %rsi
movl	%r8d, %r13d
movq	-176(%rsp), %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
