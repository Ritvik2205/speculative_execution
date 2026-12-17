	.file	"gen_spec_p2_V1t7_400c288b3efd331b.c"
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
movq	%r15, %rdi
cmpl	$-1, %eax
cmpl	$7247, 24(%r15)
movq	16(%r15), %rax
movl	(%r15), %edx
xorl	%esi, %esi
movq	%rdx, %rcx
movl	(%r15), %eax
movq	%rbp, %rsi
movl	28(%r15), %edi
movl	$1, %edx
subq	%rax, %rsi
cmpq	$-1, %rax
movzbl	(%r15), %ebx
movl	%ebx, %r9d
cmpl	$15, %r9d
.Lc1_gen_spec_end:
movq	120(%r15), %rdi
movl	$0, (%r15)
movq	$0, 80(%r15)
movl	$0, 112(%r15)
testq	%rdi, %rdi
cmpl	$-4, 116(%r15)
movq	$0, 120(%r15)
lfence
movq	16(%r15), %rax
movl	$0, 116(%r15)
movl	$0, 136(%r15)
addq	%rbp, %rax
movq	%rax, 16(%r15)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, %rdi
cmpl	$-1, %eax
cmpl	$7247, 24(%r15)
movq	16(%r15), %rax
movl	(%r15), %edx
xorl	%esi, %esi
movq	%rdx, %rcx
movl	(%r15), %eax
movq	%rbp, %rsi
movl	28(%r15), %edi
movl	$1, %edx
subq	%rax, %rsi
cmpq	$-1, %rax
movzbl	(%r15), %ebx
movl	%ebx, %r9d
cmpl	$15, %r9d
.Lc0_gen_spec_end:
movq	120(%r15), %rdi
movl	$0, (%r15)
movq	$0, 80(%r15)
movl	$0, 112(%r15)
testq	%rdi, %rdi
cmpl	$-4, 116(%r15)
movq	$0, 120(%r15)
lfence
movq	16(%r15), %rax
movl	$0, 116(%r15)
movl	$0, 136(%r15)
addq	%rbp, %rax
movq	%rax, 16(%r15)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
