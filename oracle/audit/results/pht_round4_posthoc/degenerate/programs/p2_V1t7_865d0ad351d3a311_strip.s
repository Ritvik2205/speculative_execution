	.file	"gen_spec_p2_V1t7_865d0ad351d3a311.c"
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
movq	%rsi, -16(%rsp)
movq	%rbp, %rax
movq	%r8, -24(%rsp)
movq	-24(%rsp), %r8
movl	%esi, %r10d
movl	%esi, -32(%rsp)
movb	%sil, -40(%rsp)
shrq	$16, %r10
movzbl	%sil, %esi
movq	%rsi, -48(%rsp)
movq	%r10, -56(%rsp)
xorl	%esi, %esi
testq	%r12, %r12
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
lfence
movq	-64(%r12), %rsi
testq	%rsi, %rsi
movl	-240(%rsp), %eax
cmpl	$1, %r10d
cmpl	$2, -144(%rsp)
orq	$4, %rcx
movq	%rsi, -128(%rbx)
movq	%rcx, %rsi
movq	-200(%r13), %r10
movq	%r11, %rax
orq	$1, %rsi
testq	%r9, %rdx
movq	$0, -200(%r8)
cmovne	%rsi, %rcx
movl	-8(%rsp), %esi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rsi, -16(%rsp)
movq	%rbp, %rax
movq	%r8, -24(%rsp)
movq	-24(%rsp), %r8
movl	%esi, %r10d
movl	%esi, -32(%rsp)
movb	%sil, -40(%rsp)
shrq	$16, %r10
movzbl	%sil, %esi
movq	%rsi, -48(%rsp)
movq	%r10, -56(%rsp)
xorl	%esi, %esi
testq	%r12, %r12
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
lfence
movq	-64(%r12), %rsi
testq	%rsi, %rsi
movl	-240(%rsp), %eax
cmpl	$1, %r10d
cmpl	$2, -144(%rsp)
orq	$4, %rcx
movq	%rsi, -128(%rbx)
movq	%rcx, %rsi
movq	-200(%r13), %r10
movq	%r11, %rax
orq	$1, %rsi
testq	%r9, %rdx
movq	$0, -200(%r8)
cmovne	%rsi, %rcx
movl	-8(%rsp), %esi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
