	.file	"gen_spec_p2_V1t7_b2e6b65b416b155a.c"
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
movq	%rbx, -8(%rsp)
leaq	-16(%rsp), %r10
movq	%r10, %rbx
movq	%rcx, -24(%rsp)
movl	%r13d, %ecx
movq	$0, (%r15)
movq	$0, -32(%rsp)
movl	%esi, %r9d
testl	%esi, %esi
movq	-8(%rsp), %rsi
movq	%r13, -16(%rsp)
xorl	%r8d, %r13d
movl	-8(%r15), %ebx
cmpb	$256, %bl
.Lc1_gen_spec_end:
movl	$0, -48(%rsp)
lfence
movq	%rsi, -56(%rsp)
xorl	%esi, %esi
movl	$0, -64(%rsp)
movl	$8, %esi
cmpq	%rsi, %rdx
cmovbe	%rcx, %rsi
movl	%esi, -64(%rsp)
subq	%rsi, %rdx
movq	%r10, %rbx
movzbl	%cl, %ecx
sall	$2, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rbx, -8(%rsp)
leaq	-16(%rsp), %r10
movq	%r10, %rbx
movq	%rcx, -24(%rsp)
movl	%r13d, %ecx
movq	$0, (%r15)
movq	$0, -32(%rsp)
movl	%esi, %r9d
testl	%esi, %esi
movq	-8(%rsp), %rsi
movq	%r13, -16(%rsp)
xorl	%r8d, %r13d
movl	-8(%r15), %ebx
cmpb	$256, %bl
.Lc0_gen_spec_end:
movl	$0, -48(%rsp)
lfence
movq	%rsi, -56(%rsp)
xorl	%esi, %esi
movl	$0, -64(%rsp)
movl	$8, %esi
cmpq	%rsi, %rdx
cmovbe	%rcx, %rsi
movl	%esi, -64(%rsp)
subq	%rsi, %rdx
movq	%r10, %rbx
movzbl	%cl, %ecx
sall	$2, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
