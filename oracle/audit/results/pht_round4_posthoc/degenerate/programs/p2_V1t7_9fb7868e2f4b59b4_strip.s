	.file	"gen_spec_p2_V1t7_9fb7868e2f4b59b4.c"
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
movq	8(%r15), %rdx
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc1_gen_spec_end:
movq	(%r15), %rcx
addq	$12, %rdi
cmpq	%rdx, %rcx
subq	%rcx, %rdx
leaq	(%rdi,%rdx,4), %rdi
addq	$16, %r15
cmpq	%rsi, %r15
movq	%r13, %rsi
testq	%r15, %r15
addl	$1, %r9d
leaq	24(%r15), %rcx
movslq	%r9d, %r9
movq	%rcx, (%r8)
salq	$3, %r9
movq	%rcx, 16(%rsp)
leaq	(%rcx,%r9), %r8
testq	%rbx, %rbx
movq	%r8, (%rbx)
leaq	-8(%r8,%r9), %rdi
lfence
testl	%r12d, %r12d
subl	$1, %r12d
shrl	%r12d
movl	%r12d, %esi
movq	16(%rsp), %r12
leaq	32(%r15,%rsi,8), %r15
movq	%rsi, 24(%rsp)
movq	%r15, 8(%rsp)
movq	32(%r13), %rdx
subq	%r15, %rbx
leaq	0(,%rbx,4), %r9
leaq	(%rdx,%r15,4), %rsi
movq	%r9, %rdx
movq	%r15, %rdi
leaq	(%r15,%r9), %r15
addq	$8, %r12
movq	%rdi, -8(%r12)
testq	%r8, %r8
movq	%rbx, (%r8)
addq	$8, %r8
movl	$0, (%r15)
leaq	4(%r15), %rdi
cmpq	%r12, 8(%rsp)
movq	0(%rbp), %rbx
movq	-8(%rbp), %r15
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	8(%r15), %rdx
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc0_gen_spec_end:
movq	(%r15), %rcx
addq	$12, %rdi
cmpq	%rdx, %rcx
subq	%rcx, %rdx
leaq	(%rdi,%rdx,4), %rdi
addq	$16, %r15
cmpq	%rsi, %r15
movq	%r13, %rsi
testq	%r15, %r15
addl	$1, %r9d
leaq	24(%r15), %rcx
movslq	%r9d, %r9
movq	%rcx, (%r8)
salq	$3, %r9
movq	%rcx, 16(%rsp)
leaq	(%rcx,%r9), %r8
testq	%rbx, %rbx
movq	%r8, (%rbx)
leaq	-8(%r8,%r9), %rdi
lfence
testl	%r12d, %r12d
subl	$1, %r12d
shrl	%r12d
movl	%r12d, %esi
movq	16(%rsp), %r12
leaq	32(%r15,%rsi,8), %r15
movq	%rsi, 24(%rsp)
movq	%r15, 8(%rsp)
movq	32(%r13), %rdx
subq	%r15, %rbx
leaq	0(,%rbx,4), %r9
leaq	(%rdx,%r15,4), %rsi
movq	%r9, %rdx
movq	%r15, %rdi
leaq	(%r15,%r9), %r15
addq	$8, %r12
movq	%rdi, -8(%r12)
testq	%r8, %r8
movq	%rbx, (%r8)
addq	$8, %r8
movl	$0, (%r15)
leaq	4(%r15), %rdi
cmpq	%r12, 8(%rsp)
movq	0(%rbp), %rbx
movq	-8(%rbp), %r15
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
