	.file	"gen_spec_p2_V1t7_c14a7d26e187b997.c"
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
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc1_gen_spec_end:
cmpl	$7247, %eax
cmpl	$1, 68(%r15)
lfence
movq	16(%r15), %rax
movl	(%r15), %edx
xorl	%esi, %esi
movq	%rdx, %rcx
cmpq	%rbp, %rdx
movl	%edx, %esi
movq	%rbp, %rcx
movl	%ebp, %edx
subl	%ebp, %esi
addq	%rcx, %rax
addq	%rdx, 8(%r15)
movl	%esi, (%r15)
movq	%rax, 16(%r15)
movq	%rbp, %rcx
addq	%rax, %rcx
movq	$-1, %rax
movq	%r15, %rdi
cmpl	$-1, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc0_gen_spec_end:
cmpl	$7247, %eax
cmpl	$1, 68(%r15)
lfence
movq	16(%r15), %rax
movl	(%r15), %edx
xorl	%esi, %esi
movq	%rdx, %rcx
cmpq	%rbp, %rdx
movl	%edx, %esi
movq	%rbp, %rcx
movl	%ebp, %edx
subl	%ebp, %esi
addq	%rcx, %rax
addq	%rdx, 8(%r15)
movl	%esi, (%r15)
movq	%rax, 16(%r15)
movq	%rbp, %rcx
addq	%rax, %rcx
movq	$-1, %rax
movq	%r15, %rdi
cmpl	$-1, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
