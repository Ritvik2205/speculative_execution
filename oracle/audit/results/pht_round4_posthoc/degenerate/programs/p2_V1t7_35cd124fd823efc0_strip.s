	.file	"gen_spec_p2_V1t7_35cd124fd823efc0.c"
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
movq	%rdx, -16(%rsp)
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
leaq	-8(%rsp), %rsi
movq	%rsi, %rdx
movq	%r13, -24(%rsp)
movl	%ecx, %r13d
movq	$0, (%rax)
movq	$0, -32(%rsp)
lfence
movl	%r12d, %edx
testl	%r12d, %r12d
movq	-16(%rsp), %r12
movq	%r12, -8(%rsp)
xorl	%esi, %r12d
movl	$0, -48(%rsp)
movq	%r12, -56(%rsp)
xorl	%r12d, %r12d
movl	$0, -64(%rsp)
movl	$4096, %r12d
cmpq	%r12, %rcx
cmovbe	%r13, %r12
movl	%r12d, -64(%rsp)
subq	%r12, %r13
movq	%rsi, %rdx
movzbl	%r13b, %r13d
sall	$2, %r13d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rdx, -16(%rsp)
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
leaq	-8(%rsp), %rsi
movq	%rsi, %rdx
movq	%r13, -24(%rsp)
movl	%ecx, %r13d
movq	$0, (%rax)
movq	$0, -32(%rsp)
lfence
movl	%r12d, %edx
testl	%r12d, %r12d
movq	-16(%rsp), %r12
movq	%r12, -8(%rsp)
xorl	%esi, %r12d
movl	$0, -48(%rsp)
movq	%r12, -56(%rsp)
xorl	%r12d, %r12d
movl	$0, -64(%rsp)
movl	$4096, %r12d
cmpq	%r12, %rcx
cmovbe	%r13, %r12
movl	%r12d, -64(%rsp)
subq	%r12, %r13
movq	%rsi, %rdx
movzbl	%r13b, %r13d
sall	$2, %r13d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
