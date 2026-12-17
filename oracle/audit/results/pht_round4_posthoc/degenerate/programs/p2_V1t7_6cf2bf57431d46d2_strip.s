	.file	"gen_spec_p2_V1t7_6cf2bf57431d46d2.c"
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
movq %r15, 40(%rsp)
cmpq	$65535, %rax
movl	40(%rsp), %eax
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
orl	192(%rsp), %eax
lfence
cmpl	$65535, %eax
cmpl	$1, 112(%rbx)
testq	%rsi, %rsi
movq	%rsi, %rdi
movl	%eax, %ecx
movl	%eax, 16(%rsp)
movzbl	%ch, %eax
movb	%cl, 46(%rsp)
movq	%rax, 88(%rsp)
movq	%rcx, %rax
shrq	$16, %rax
movq	%rax, 56(%rsp)
testq	%r12, %r12
movq	%r12, %rdi
movq	%rcx, 64(%rsp)
movq	64(%rsp), %rcx
movl	%eax, %edx
movl	%eax, 12(%rsp)
movb	%al, 47(%rsp)
shrq	$16, %rdx
movzbl	%ah, %eax
movq	%rax, 48(%rsp)
movq	%rdx, 32(%rsp)
xorl	%eax, %eax
movq	24(%rbp), %rax
testq	%rax, %rax
movl	216(%rsp), %edi
leal	-8(%rdi), %edx
cmpl	$1, %edx
cmpl	$2, 216(%rsp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 40(%rsp)
cmpq	$65535, %rax
movl	40(%rsp), %eax
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
orl	192(%rsp), %eax
lfence
cmpl	$65535, %eax
cmpl	$1, 112(%rbx)
testq	%rsi, %rsi
movq	%rsi, %rdi
movl	%eax, %ecx
movl	%eax, 16(%rsp)
movzbl	%ch, %eax
movb	%cl, 46(%rsp)
movq	%rax, 88(%rsp)
movq	%rcx, %rax
shrq	$16, %rax
movq	%rax, 56(%rsp)
testq	%r12, %r12
movq	%r12, %rdi
movq	%rcx, 64(%rsp)
movq	64(%rsp), %rcx
movl	%eax, %edx
movl	%eax, 12(%rsp)
movb	%al, 47(%rsp)
shrq	$16, %rdx
movzbl	%ah, %eax
movq	%rax, 48(%rsp)
movq	%rdx, 32(%rsp)
xorl	%eax, %eax
movq	24(%rbp), %rax
testq	%rax, %rax
movl	216(%rsp), %edi
leal	-8(%rdi), %edx
cmpl	$1, %edx
cmpl	$2, 216(%rsp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
