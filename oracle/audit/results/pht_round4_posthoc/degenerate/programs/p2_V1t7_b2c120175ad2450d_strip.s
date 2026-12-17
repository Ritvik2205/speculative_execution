	.file	"gen_spec_p2_V1t7_b2c120175ad2450d.c"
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
testq	%r15, %r15
movl	-8(%rcx), %r8d
movl	%r8d, (%r15)
testq	%rax, %rax
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
lfence
movl	-16(%rcx), %r8d
movl	%r8d, (%rax)
movq	-24(%rsp), %r8
testq	%r8, %r8
movl	$0, (%r8)
movl	$0, -32(%rcx)
leaq	-40(%rcx), %rsi
movq	%rcx, %rsi
movl	-32(%rcx), %r8d
testl	%r8d, %r8d
leaq	-40(%rcx), %r8
leaq	-24(%rcx), %rdx
movq	%r8, (%rsp)
cmpl	$4, %edx
movq	%r13, -48(%rcx)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testq	%r15, %r15
movl	-8(%rcx), %r8d
movl	%r8d, (%r15)
testq	%rax, %rax
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
lfence
movl	-16(%rcx), %r8d
movl	%r8d, (%rax)
movq	-24(%rsp), %r8
testq	%r8, %r8
movl	$0, (%r8)
movl	$0, -32(%rcx)
leaq	-40(%rcx), %rsi
movq	%rcx, %rsi
movl	-32(%rcx), %r8d
testl	%r8d, %r8d
leaq	-40(%rcx), %r8
leaq	-24(%rcx), %rdx
movq	%r8, (%rsp)
cmpl	$4, %edx
movq	%r13, -48(%rcx)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
