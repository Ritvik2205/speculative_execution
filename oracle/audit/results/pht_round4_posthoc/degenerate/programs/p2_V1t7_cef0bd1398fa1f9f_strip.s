	.file	"gen_spec_p2_V1t7_cef0bd1398fa1f9f.c"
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
movq	%rsi, -8(%rsp)
movq	%rbp, %r9
movq	%rdi, -16(%rsp)
movq	-16(%rsp), %rdi
movl	%esi, %r8d
movl	%esi, -24(%rsp)
movb	%sil, -32(%rsp)
cmpl	%r9d, -16(%r15)
.Lc1_gen_spec_end:
shrq	$16, %r8
lfence
movzbl	%sil, %esi
movq	%rsi, -40(%rsp)
movq	%r8, -48(%rsp)
xorl	%esi, %esi
testq	%r15, %r15
movq	-56(%r15), %rsi
testq	%rsi, %rsi
movl	-64(%rsp), %r9d
cmpl	$1, %r8d
cmpl	$2, -64(%rsp)
orq	$4, %r11
movq	%rsi, -168(%r12)
movq	%r11, %rsi
movq	-184(%r12), %r8
movq	%r12, %r9
orq	$1, %rsi
testq	%rax, %rsi
movq	$0, -136(%r12)
cmovne	%rsi, %r11
movl	-160(%rsp), %esi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rsi, -8(%rsp)
movq	%rbp, %r9
movq	%rdi, -16(%rsp)
movq	-16(%rsp), %rdi
movl	%esi, %r8d
movl	%esi, -24(%rsp)
movb	%sil, -32(%rsp)
cmpl	%r9d, -16(%r15)
.Lc0_gen_spec_end:
shrq	$16, %r8
lfence
movzbl	%sil, %esi
movq	%rsi, -40(%rsp)
movq	%r8, -48(%rsp)
xorl	%esi, %esi
testq	%r15, %r15
movq	-56(%r15), %rsi
testq	%rsi, %rsi
movl	-64(%rsp), %r9d
cmpl	$1, %r8d
cmpl	$2, -64(%rsp)
orq	$4, %r11
movq	%rsi, -168(%r12)
movq	%r11, %rsi
movq	-184(%r12), %r8
movq	%r12, %r9
orq	$1, %rsi
testq	%rax, %rsi
movq	$0, -136(%r12)
cmovne	%rsi, %r11
movl	-160(%rsp), %esi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
