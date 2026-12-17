	.file	"gen_spec_p2_V1t7_d8e40efc27a39ba8.c"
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
movq %r15, (%rsp)
movl	%esi, %ebx
movq	%rbp, 8(%rsp)
movq	%rsp, %rdx
testl	%eax, %eax
movabsq	$9223372036854775794, %rdx
movq	(%rsp), %rax
cmpq	%rax, %rdx
leaq	26(%rax,%rax), %rdi
movq	%r13, %rsi
testq	%rax, %rax
leaq	24(%rax), %rcx
leal	(%rbx,%rbx), %eax
movq	(%rsp), %r8
movq	104(%r13,%rax,8), %rsi
movq	32(%r13), %rax
movq	%rcx, %rdi
cmpl	$-4, -8(%r15)
.Lc1_gen_spec_end:
leaq	(%r8,%r8), %rdx
leaq	(%rax,%rsi,2), %rsi
movq	%rax, %rcx
xorl	%eax, %eax
lfence
movw	%ax, (%rcx,%r8,2)
xorl	%eax, %eax
movq	%rcx, (%r12)
movq	%r8, 0(%rbp)
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, (%rsp)
movl	%esi, %ebx
movq	%rbp, 8(%rsp)
movq	%rsp, %rdx
testl	%eax, %eax
movabsq	$9223372036854775794, %rdx
movq	(%rsp), %rax
cmpq	%rax, %rdx
leaq	26(%rax,%rax), %rdi
movq	%r13, %rsi
testq	%rax, %rax
leaq	24(%rax), %rcx
leal	(%rbx,%rbx), %eax
movq	(%rsp), %r8
movq	104(%r13,%rax,8), %rsi
movq	32(%r13), %rax
movq	%rcx, %rdi
cmpl	$-4, -8(%r15)
.Lc0_gen_spec_end:
leaq	(%r8,%r8), %rdx
leaq	(%rax,%rsi,2), %rsi
movq	%rax, %rcx
xorl	%eax, %eax
lfence
movw	%ax, (%rcx,%r8,2)
xorl	%eax, %eax
movq	%rcx, (%r12)
movq	%r8, 0(%rbp)
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
