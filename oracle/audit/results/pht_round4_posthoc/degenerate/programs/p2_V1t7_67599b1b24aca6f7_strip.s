	.file	"gen_spec_p2_V1t7_67599b1b24aca6f7.c"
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
movq	%rbp, -16(%rsp)
testq	%rsi, %rsi
movq	-2072(%rbp), %rdi
leaq	-8(%rbp), %r9
movq	%rsi, %rax
cmpq	%r12, %rdi
subq	%rdi, %r12
movq	%r8, %rax
leaq	(%rsi,%r12), %rcx
testl	%r12d, %r12d
movq	-8(%r9), %rsi
addq	$8, %r9
testq	%rsi, %rsi
leaq	fn_target, %rdi
xorl	%r9d, %r9d
movq	%r8, %rax
movq	%r12, %rbx
movq	%r12, %rax
movq	%r12, -32(%rsp)
movq	%r9, (%rbp,%r9)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movq	-8(%rsp), %r9
movq	%r9, %rax
movq	%r12, -40(%rsp)
cmpl	$32, %r12d
leaq	-48(%rsp), %r8
leaq	-56(%r12), %rcx
lfence
movl	$33, %edx
movq	%r9, %rax
movq	%r8, %rax
movq	%r8, %rax
movq	%r8, %rax
movl	%r12d, %r9d
movq	(%rdi), %rsi
movq	%rsi, %rax
cmpl	%r12d, %r9d
movl	%r9d, %esi
subl	%r12d, %edi
subl	$1, %eax
movslq	%r11d, %rbx
cmpb	$47, -48(%rsp,%r9)
movslq	%r12d, %rdx
movq	%rbp, %rax
movq	%rsi, %rdx
subq	%r12, %rax
addq	%r8, %rax
testl	%r12d, %r12d
movq	-8(%rdi), %r12
addq	$8, %rdi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
movq	%rbp, -16(%rsp)
testq	%rsi, %rsi
movq	-2072(%rbp), %rdi
leaq	-8(%rbp), %r9
movq	%rsi, %rax
cmpq	%r12, %rdi
subq	%rdi, %r12
movq	%r8, %rax
leaq	(%rsi,%r12), %rcx
testl	%r12d, %r12d
movq	-8(%r9), %rsi
addq	$8, %r9
testq	%rsi, %rsi
leaq	fn_target, %rdi
xorl	%r9d, %r9d
movq	%r8, %rax
movq	%r12, %rbx
movq	%r12, %rax
movq	%r12, -32(%rsp)
movq	%r9, (%rbp,%r9)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movq	-8(%rsp), %r9
movq	%r9, %rax
movq	%r12, -40(%rsp)
cmpl	$32, %r12d
leaq	-48(%rsp), %r8
leaq	-56(%r12), %rcx
lfence
movl	$33, %edx
movq	%r9, %rax
movq	%r8, %rax
movq	%r8, %rax
movq	%r8, %rax
movl	%r12d, %r9d
movq	(%rdi), %rsi
movq	%rsi, %rax
cmpl	%r12d, %r9d
movl	%r9d, %esi
subl	%r12d, %edi
subl	$1, %eax
movslq	%r11d, %rbx
cmpb	$47, -48(%rsp,%r9)
movslq	%r12d, %rdx
movq	%rbp, %rax
movq	%rsi, %rdx
subq	%r12, %rax
addq	%r8, %rax
testl	%r12d, %r12d
movq	-8(%rdi), %r12
addq	$8, %rdi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
