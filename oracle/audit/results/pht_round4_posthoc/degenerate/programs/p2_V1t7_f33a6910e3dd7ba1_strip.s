	.file	"gen_spec_p2_V1t7_f33a6910e3dd7ba1.c"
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
movq	%rcx, -8(%rdi)
movq	-16(%rdi), %rcx
subq	%r10, %rcx
sarq	$2, %rcx
movq	%rcx, -24(%rdi)
leaq	-32(%rdi), %rcx
leaq	-40(%rdi), %rdi
movq	%rcx, -48(%rdi)
cmpl	$1, %r8d
movl	$1, %edx
movq	(%rsi), %rcx
movq	-56(%rsi), %rcx
addl	$1, %edx
subq	%r10, %rcx
subq	%r10, %rsi
sarq	$2, %rcx
sarq	$2, %r13
movq	%rcx, (%rdi)
movq	%rdi, -56(%rdi)
cmpq	$-1, %rcx
movl	%edx, -56(%r15)
addq	$16, %rdi
addq	$16, %rsi
cmpl	%edx, %r8d
movq	%rbx, %rcx
movq	-64(%r8), %rdi
movq	%r15, %rdx
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
xorl	%ecx, %ecx
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rcx, -8(%rdi)
movq	-16(%rdi), %rcx
subq	%r10, %rcx
sarq	$2, %rcx
movq	%rcx, -24(%rdi)
leaq	-32(%rdi), %rcx
leaq	-40(%rdi), %rdi
movq	%rcx, -48(%rdi)
cmpl	$1, %r8d
movl	$1, %edx
movq	(%rsi), %rcx
movq	-56(%rsi), %rcx
addl	$1, %edx
subq	%r10, %rcx
subq	%r10, %rsi
sarq	$2, %rcx
sarq	$2, %r13
movq	%rcx, (%rdi)
movq	%rdi, -56(%rdi)
cmpq	$-1, %rcx
movl	%edx, -56(%r15)
addq	$16, %rdi
addq	$16, %rsi
cmpl	%edx, %r8d
movq	%rbx, %rcx
movq	-64(%r8), %rdi
movq	%r15, %rdx
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
xorl	%ecx, %ecx
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
