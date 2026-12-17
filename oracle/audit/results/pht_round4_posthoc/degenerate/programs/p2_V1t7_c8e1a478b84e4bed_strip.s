	.file	"gen_spec_p2_V1t7_c8e1a478b84e4bed.c"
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
movq	8(%rax), %rdx
movq	(%rax), %rcx
addq	$12, %rdi
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc1_gen_spec_end:
cmpq	%rdx, %rcx
subq	%rcx, %rdx
leaq	(%rdi,%rdx,4), %rdi
addq	$16, %rax
cmpq	%rsi, %rax
movq	%r13, %rsi
testq	%rax, %rax
addl	$1, %r9d
leaq	24(%rax), %rcx
movslq	%r9d, %r9
movq	%rcx, (%r8)
salq	$3, %r9
movq	%rcx, 16(%rsp)
leaq	(%rcx,%r9), %r8
testq	%r15, %r15
movq	%r8, (%r15)
leaq	-8(%r8,%r9), %rdi
lfence
testl	%r12d, %r12d
subl	$1, %r12d
shrl	%r12d
movl	%r12d, %esi
movq	16(%rsp), %r12
leaq	32(%rax,%rsi,8), %rax
movq	%rsi, 24(%rsp)
movq	%rax, 8(%rsp)
movq	32(%r13), %rdx
subq	%rax, %r15
leaq	0(,%r15,4), %r9
leaq	(%rdx,%rax,4), %rsi
movq	%r9, %rdx
movq	%rax, %rdi
leaq	(%rax,%r9), %rax
addq	$8, %r12
movq	%rdi, -8(%r12)
testq	%r8, %r8
movq	%r15, (%r8)
addq	$8, %r8
movl	$0, (%rax)
leaq	4(%rax), %rdi
cmpq	%r12, 8(%rsp)
movq	0(%rbp), %r15
movq	-8(%rbp), %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	8(%rax), %rdx
movq	(%rax), %rcx
addq	$12, %rdi
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc0_gen_spec_end:
cmpq	%rdx, %rcx
subq	%rcx, %rdx
leaq	(%rdi,%rdx,4), %rdi
addq	$16, %rax
cmpq	%rsi, %rax
movq	%r13, %rsi
testq	%rax, %rax
addl	$1, %r9d
leaq	24(%rax), %rcx
movslq	%r9d, %r9
movq	%rcx, (%r8)
salq	$3, %r9
movq	%rcx, 16(%rsp)
leaq	(%rcx,%r9), %r8
testq	%r15, %r15
movq	%r8, (%r15)
leaq	-8(%r8,%r9), %rdi
lfence
testl	%r12d, %r12d
subl	$1, %r12d
shrl	%r12d
movl	%r12d, %esi
movq	16(%rsp), %r12
leaq	32(%rax,%rsi,8), %rax
movq	%rsi, 24(%rsp)
movq	%rax, 8(%rsp)
movq	32(%r13), %rdx
subq	%rax, %r15
leaq	0(,%r15,4), %r9
leaq	(%rdx,%rax,4), %rsi
movq	%r9, %rdx
movq	%rax, %rdi
leaq	(%rax,%r9), %rax
addq	$8, %r12
movq	%rdi, -8(%r12)
testq	%r8, %r8
movq	%r15, (%r8)
addq	$8, %r8
movl	$0, (%rax)
leaq	4(%rax), %rdi
cmpq	%r12, 8(%rsp)
movq	0(%rbp), %r15
movq	-8(%rbp), %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
