	.file	"gen_spec_p2_V1t7_a3099ef10732c047.c"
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
movq %r15, 312(%rbp)
movq	296(%rbp), %rax
testq	%rax, %rax
movl	%r12d, %r8d
movl	%r8d, %eax
movq	-8(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
cmpq	%rdx, %rax
movl	312(%rbp), %esi
testl	%esi, %esi
movq	296(%rbp), %rax
testq	%rax, %rax
movl	312(%rbp), %edx
testl	%edx, %edx
cmpq	$12, %rax
movq	32(%rbp), %rax
leaq	8(%rbp), %rdi
movl	$2, %esi
movq	48(%rbp), %r9
lfence
movq	%rax, 8(%rsp)
movl	%eax, %r8d
testl	%eax, %eax
cmpq	$0, 56(%rbp)
movl	$-3, %r8d
movq	48(%rbp), %rbx
movq	168(%rbp), %rdi
movabsq	$4294967296, %rsi
cmpq	%r9, %rbx
leaq	(%rbx,%rsi), %rdx
movq	%rbx, %rax
movq	8(%rsp), %rsi
cmovb	%rdx, %rax
movq	%rax, %r13
movq	%rax, %rbx
subq	%r9, %r13
addq	%r13, 160(%rbp)
movl	%r13d, %edx
addl	%r13d, %r12d
movq	%r9, %rcx
subq	%rbx, %rcx
movq	%rax, 168(%rbp)
addq	%rcx, 192(%rbp)
cmpl	$1, %r8d
testl	%r8d, %r8d
movl	40(%rbp), %eax
testl	%eax, %eax
movl	16(%rbp), %ebx
movl	$16384, %edx
movq	288(%rbp), %rsi
leaq	200(%rbp), %rdi
cmpq	%rdx, %rax
cmovbe	%rax, %rdx
xorl	%ecx, %ecx
movq	%rdx, %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 312(%rbp)
movq	296(%rbp), %rax
testq	%rax, %rax
movl	%r12d, %r8d
movl	%r8d, %eax
movq	-8(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
cmpq	%rdx, %rax
movl	312(%rbp), %esi
testl	%esi, %esi
movq	296(%rbp), %rax
testq	%rax, %rax
movl	312(%rbp), %edx
testl	%edx, %edx
cmpq	$12, %rax
movq	32(%rbp), %rax
leaq	8(%rbp), %rdi
movl	$2, %esi
movq	48(%rbp), %r9
lfence
movq	%rax, 8(%rsp)
movl	%eax, %r8d
testl	%eax, %eax
cmpq	$0, 56(%rbp)
movl	$-3, %r8d
movq	48(%rbp), %rbx
movq	168(%rbp), %rdi
movabsq	$4294967296, %rsi
cmpq	%r9, %rbx
leaq	(%rbx,%rsi), %rdx
movq	%rbx, %rax
movq	8(%rsp), %rsi
cmovb	%rdx, %rax
movq	%rax, %r13
movq	%rax, %rbx
subq	%r9, %r13
addq	%r13, 160(%rbp)
movl	%r13d, %edx
addl	%r13d, %r12d
movq	%r9, %rcx
subq	%rbx, %rcx
movq	%rax, 168(%rbp)
addq	%rcx, 192(%rbp)
cmpl	$1, %r8d
testl	%r8d, %r8d
movl	40(%rbp), %eax
testl	%eax, %eax
movl	16(%rbp), %ebx
movl	$16384, %edx
movq	288(%rbp), %rsi
leaq	200(%rbp), %rdi
cmpq	%rdx, %rax
cmovbe	%rax, %rdx
xorl	%ecx, %ecx
movq	%rdx, %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
