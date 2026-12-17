	.file	"gen_spec_p2_V1t7_6d13d9dcfe4eb942.c"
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
movq	%rdi, %rbx
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
movq	(%r15), %rax
movq	%r15, %rdi
addq	$2, %rax
cmpq	$1, %rax
movq	32(%rbx), %rax
lfence
subl	$1, 4(%rbx)
testq	%rax, %rax
movq	24(%rbx), %rdi
addq	%rbp, %rdi
movq	$0, 16(%rdi)
movq	8(%rbx), %rax
movq	$-2, (%rdi)
cmpq	%rdi, 16(%rbx)
cmpq	%rax, %rdi
movq	32(%rdi), %rdx
movq	24(%rdi), %rax
movq	%rax, 24(%rdx)
movq	%rdx, 32(%rax)
pxor	%xmm0, %xmm0
xorl	%eax, %eax
movups	%xmm0, 24(%rdi)
movq	24(%rdi), %rax
movq	$0, 32(%rax)
movq	%rax, 8(%rbx)
cmpq	%rax, %rdi
movq	32(%rdi), %rax
movq	$0, 24(%rax)
movq	%rax, 16(%rbx)
pxor	%xmm0, %xmm0
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rdi, %rbx
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
movq	(%r15), %rax
movq	%r15, %rdi
addq	$2, %rax
cmpq	$1, %rax
movq	32(%rbx), %rax
lfence
subl	$1, 4(%rbx)
testq	%rax, %rax
movq	24(%rbx), %rdi
addq	%rbp, %rdi
movq	$0, 16(%rdi)
movq	8(%rbx), %rax
movq	$-2, (%rdi)
cmpq	%rdi, 16(%rbx)
cmpq	%rax, %rdi
movq	32(%rdi), %rdx
movq	24(%rdi), %rax
movq	%rax, 24(%rdx)
movq	%rdx, 32(%rax)
pxor	%xmm0, %xmm0
xorl	%eax, %eax
movups	%xmm0, 24(%rdi)
movq	24(%rdi), %rax
movq	$0, 32(%rax)
movq	%rax, 8(%rbx)
cmpq	%rax, %rdi
movq	32(%rdi), %rax
movq	$0, 24(%rax)
movq	%rax, 16(%rbx)
pxor	%xmm0, %xmm0
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
