	.file	"gen_spec_p2_V1t7_f27bd006e42a0725.c"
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
movq	%r15, -8(%rbp)
cmpq	$65535, %rsi
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
lfence
movl	-16(%rsp), %esi
orl	-24(%rsp), %esi
cmpl	$65535, %esi
cmpl	$1, -32(%r13)
testq	%r12, %r12
movq	%r12, %rdi
movl	%esi, %r11d
movl	%esi, -40(%rsp)
movzbl	%r11b, %esi
movb	%r11b, -48(%rsp)
movq	%rsi, -56(%rsp)
movq	%r11, %rsi
shrq	$16, %rsi
movq	%rsi, -64(%rsp)
testq	%r10, %r10
movq	%r10, %rdi
movq	%r11, -224(%rsp)
movq	-152(%rsp), %r11
movl	%esi, %r12d
movl	%esi, -248(%rsp)
movb	%sil, -152(%rsp)
shrq	$16, %rcx
movzbl	%sil, %esi
movq	%rsi, -224(%rsp)
movq	%rcx, -176(%rsp)
xorl	%esi, %esi
movq	-8(%rbp), %rsi
testq	%rsi, %rsi
movl	-192(%rsp), %edi
cmpl	$1, %esi
cmpl	$2, -248(%rsp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
cmpq	$65535, %rsi
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
lfence
movl	-16(%rsp), %esi
orl	-24(%rsp), %esi
cmpl	$65535, %esi
cmpl	$1, -32(%r13)
testq	%r12, %r12
movq	%r12, %rdi
movl	%esi, %r11d
movl	%esi, -40(%rsp)
movzbl	%r11b, %esi
movb	%r11b, -48(%rsp)
movq	%rsi, -56(%rsp)
movq	%r11, %rsi
shrq	$16, %rsi
movq	%rsi, -64(%rsp)
testq	%r10, %r10
movq	%r10, %rdi
movq	%r11, -224(%rsp)
movq	-152(%rsp), %r11
movl	%esi, %r12d
movl	%esi, -248(%rsp)
movb	%sil, -152(%rsp)
shrq	$16, %rcx
movzbl	%sil, %esi
movq	%rsi, -224(%rsp)
movq	%rcx, -176(%rsp)
xorl	%esi, %esi
movq	-8(%rbp), %rsi
testq	%rsi, %rsi
movl	-192(%rsp), %edi
cmpl	$1, %esi
cmpl	$2, -248(%rsp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
