	.file	"gen_spec_p2_V1t7_3260aba73a663a32.c"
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
cmpq	$65535, %r11
movl	-16(%rsp), %r11d
orl	-24(%rsp), %r11d
cmpl	$65535, %r11d
cmpl	$1, -32(%rbx)
testq	%r13, %r13
movq	%r13, %rsi
movl	%r11d, %ecx
movl	%r11d, -40(%rsp)
movzbl	%cl, %r11d
movb	%cl, -48(%rsp)
movq	%r11, -56(%rsp)
movq	%rcx, %r11
shrq	$16, %r11
movq	%r11, -64(%rsp)
testq	%r8, %r8
movq	%r8, %rsi
movq	%rcx, -200(%rsp)
movl	-24(%r15), %r8d
testl	%r8d, %r8d
.Lc1_gen_spec_end:
movq	-152(%rsp), %rcx
movl	%r11d, %edx
movl	%r11d, -192(%rsp)
movb	%r11b, -192(%rsp)
lfence
shrq	$16, %r13
movzbl	%r11b, %r11d
movq	%r11, -184(%rsp)
movq	%rcx, -232(%rsp)
xorl	%r11d, %r11d
movq	-160(%rbp), %r11
testq	%r11, %r11
movl	-8(%rsp), %esi
cmpl	$1, %r8d
cmpl	$2, -8(%rsp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
cmpq	$65535, %r11
movl	-16(%rsp), %r11d
orl	-24(%rsp), %r11d
cmpl	$65535, %r11d
cmpl	$1, -32(%rbx)
testq	%r13, %r13
movq	%r13, %rsi
movl	%r11d, %ecx
movl	%r11d, -40(%rsp)
movzbl	%cl, %r11d
movb	%cl, -48(%rsp)
movq	%r11, -56(%rsp)
movq	%rcx, %r11
shrq	$16, %r11
movq	%r11, -64(%rsp)
testq	%r8, %r8
movq	%r8, %rsi
movq	%rcx, -200(%rsp)
movl	-24(%r15), %r8d
testl	%r8d, %r8d
.Lc0_gen_spec_end:
movq	-152(%rsp), %rcx
movl	%r11d, %edx
movl	%r11d, -192(%rsp)
movb	%r11b, -192(%rsp)
lfence
shrq	$16, %r13
movzbl	%r11b, %r11d
movq	%r11, -184(%rsp)
movq	%rcx, -232(%rsp)
xorl	%r11d, %r11d
movq	-160(%rbp), %r11
testq	%r11, %r11
movl	-8(%rsp), %esi
cmpl	$1, %r8d
cmpl	$2, -8(%rsp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
