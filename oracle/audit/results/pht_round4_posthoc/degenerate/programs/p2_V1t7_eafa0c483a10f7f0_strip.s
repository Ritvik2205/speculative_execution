	.file	"gen_spec_p2_V1t7_eafa0c483a10f7f0.c"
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
movq %r15, 0(%rbp)
cmpq	0(%rbp), %rdi
movl	8(%rbp), %edx
leal	-16180(%rdx), %ecx
cmpl	$31, %ecx
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
movl	8(%rdi), %r8d
testl	%r8d, %r8d
lfence
movl	88(%rbp), %esi
cmpl	$7, %esi
cmpl	$16211, %edx
movq	80(%rbp), %rax
movl	%esi, %ecx
andl	$-8, %esi
movl	$16211, 8(%rbp)
andl	$7, %ecx
movl	%esi, 88(%rbp)
shrq	%cl, %rax
movq	%rax, 80(%rbp)
movq	%rax, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 0(%rbp)
cmpq	0(%rbp), %rdi
movl	8(%rbp), %edx
leal	-16180(%rdx), %ecx
cmpl	$31, %ecx
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
movl	8(%rdi), %r8d
testl	%r8d, %r8d
lfence
movl	88(%rbp), %esi
cmpl	$7, %esi
cmpl	$16211, %edx
movq	80(%rbp), %rax
movl	%esi, %ecx
andl	$-8, %esi
movl	$16211, 8(%rbp)
andl	$7, %ecx
movl	%esi, 88(%rbp)
shrq	%cl, %rax
movq	%rax, 80(%rbp)
movq	%rax, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
