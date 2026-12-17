	.file	"gen_spec_p2_V1t7_964d16b9497ea257.c"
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
movq	%rbp, %r12
movl	-8(%rsp), %r11d
movq	-24(%rsp), %r11
movq	-32(%rsp), %r9
cmpl	$-1, %r10d
testl	%esi, %esi
movl	-40(%rsp), %r12d
testl	%r12d, %r12d
movl	-48(%rsp), %r9d
movq	-56(%rsp), %r12
testl	%r9d, %r9d
movl	-64(%rsp), %r10d
testl	%r10d, %r10d
cmpq	%rbp, %rdx
cmpb	$13, -168(%rbp)
cmpb	$10, (%rbp)
testb	$8, -216(%r15)
movl	-48(%rsp), %r10d
subl	$1, %r10d
cmpl	$1, %r10d
cmpl	$2, -224(%rsp)
cmpq	%rbp, %rdx
movzbl	(%rbp), %r10d
andl	$-64, %r10d
cmpb	$32, %r10b
cmpq	%rbp, %rdx
movl	$-1, %r11d
cmpl	$0, (%r15)
.Lc1_gen_spec_end:
movq	-168(%rsp), %rdi
movl	%r11d, %edx
testq	%r10, %rbx
movq	(%r12), %r10
movq	-136(%rsp), %r9
movq	%r10, -128(%rsp)
movq	-200(%rsp), %rbx
testq	%r9, %rbx
movl	%edx, %r11d
lfence
movq	-128(%rsp), %r10
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rbp, %r12
movl	-8(%rsp), %r11d
movq	-24(%rsp), %r11
movq	-32(%rsp), %r9
cmpl	$-1, %r10d
testl	%esi, %esi
movl	-40(%rsp), %r12d
testl	%r12d, %r12d
movl	-48(%rsp), %r9d
movq	-56(%rsp), %r12
testl	%r9d, %r9d
movl	-64(%rsp), %r10d
testl	%r10d, %r10d
cmpq	%rbp, %rdx
cmpb	$13, -168(%rbp)
cmpb	$10, (%rbp)
testb	$8, -216(%r15)
movl	-48(%rsp), %r10d
subl	$1, %r10d
cmpl	$1, %r10d
cmpl	$2, -224(%rsp)
cmpq	%rbp, %rdx
movzbl	(%rbp), %r10d
andl	$-64, %r10d
cmpb	$32, %r10b
cmpq	%rbp, %rdx
movl	$-1, %r11d
cmpl	$0, (%r15)
.Lc0_gen_spec_end:
movq	-168(%rsp), %rdi
movl	%r11d, %edx
testq	%r10, %rbx
movq	(%r12), %r10
movq	-136(%rsp), %r9
movq	%r10, -128(%rsp)
movq	-200(%rsp), %rbx
testq	%r9, %rbx
movl	%edx, %r11d
lfence
movq	-128(%rsp), %r10
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
