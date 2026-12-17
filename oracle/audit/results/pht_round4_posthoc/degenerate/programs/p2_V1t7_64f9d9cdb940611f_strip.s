	.file	"gen_spec_p2_V1t7_64f9d9cdb940611f.c"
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
movl	%ecx, %r11d
movq	%rbp, -8(%rsp)
movq	%rsp, %rsi
testl	%edi, %edi
movabsq	$16, %rsi
movq	(%rsp), %rdi
cmpq	%rdi, %rsi
leaq	-16(%rdi,%rdi), %r10
movq	%rcx, %rcx
testq	%rdi, %rdi
leaq	-24(%rdi), %rax
movq	(%rsp), %r11
movq	-32(%r9,%rdi), %rcx
movq	-40(%rdx), %rdi
movq	%rax, %r10
leaq	(%rbx,%r9), %rsi
leaq	(%rdi,%rcx), %rcx
movq	%rdi, %rax
xorl	%edi, %edi
movw	%di, (%rax,%r13)
xorl	%edi, %edi
movq	%rax, (%r15)
movq	%r10, (%rbp)
cmpl	$-4, -8(%r15)
.Lc1_gen_spec_end:
movq	-8(%rsp), %rsi
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	%ecx, %r11d
movq	%rbp, -8(%rsp)
movq	%rsp, %rsi
testl	%edi, %edi
movabsq	$16, %rsi
movq	(%rsp), %rdi
cmpq	%rdi, %rsi
leaq	-16(%rdi,%rdi), %r10
movq	%rcx, %rcx
testq	%rdi, %rdi
leaq	-24(%rdi), %rax
movq	(%rsp), %r11
movq	-32(%r9,%rdi), %rcx
movq	-40(%rdx), %rdi
movq	%rax, %r10
leaq	(%rbx,%r9), %rsi
leaq	(%rdi,%rcx), %rcx
movq	%rdi, %rax
xorl	%edi, %edi
movw	%di, (%rax,%r13)
xorl	%edi, %edi
movq	%rax, (%r15)
movq	%r10, (%rbp)
cmpl	$-4, -8(%r15)
.Lc0_gen_spec_end:
movq	-8(%rsp), %rsi
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
