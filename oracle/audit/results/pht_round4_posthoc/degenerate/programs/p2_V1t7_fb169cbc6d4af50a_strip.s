	.file	"gen_spec_p2_V1t7_fb169cbc6d4af50a.c"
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
movq %r15, 216(%rsp)
movq	%rax, 56(%rsp)
movq	%rbp, %rdi
movq	%rcx, 64(%rsp)
movq	64(%rsp), %rcx
movl	%eax, %esi
movl	%eax, 8(%rsp)
movb	%al, 47(%rsp)
shrq	$16, %rsi
movzbl	%ah, %eax
movq	%rax, 48(%rsp)
movq	%rsi, 32(%rsp)
xorl	%eax, %eax
testq	%rbx, %rbx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
movq	24(%rbx), %rax
testq	%rax, %rax
lfence
movl	216(%rsp), %edi
leal	-8(%rdi), %esi
cmpl	$1, %esi
cmpl	$2, 216(%rsp)
orq	$4, %r13
movq	%rax, 65832(%rdx)
movq	%r13, %rax
movq	88(%rdx), %rsi
movq	%rdx, %rdi
orq	$1, %rax
testq	%r12, %r12
movq	$0, 65840(%rdx)
cmovne	%rax, %r13
movl	208(%rsp), %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 216(%rsp)
movq	%rax, 56(%rsp)
movq	%rbp, %rdi
movq	%rcx, 64(%rsp)
movq	64(%rsp), %rcx
movl	%eax, %esi
movl	%eax, 8(%rsp)
movb	%al, 47(%rsp)
shrq	$16, %rsi
movzbl	%ah, %eax
movq	%rax, 48(%rsp)
movq	%rsi, 32(%rsp)
xorl	%eax, %eax
testq	%rbx, %rbx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
movq	24(%rbx), %rax
testq	%rax, %rax
lfence
movl	216(%rsp), %edi
leal	-8(%rdi), %esi
cmpl	$1, %esi
cmpl	$2, 216(%rsp)
orq	$4, %r13
movq	%rax, 65832(%rdx)
movq	%r13, %rax
movq	88(%rdx), %rsi
movq	%rdx, %rdi
orq	$1, %rax
testq	%r12, %r12
movq	$0, 65840(%rdx)
cmovne	%rax, %r13
movl	208(%rsp), %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
