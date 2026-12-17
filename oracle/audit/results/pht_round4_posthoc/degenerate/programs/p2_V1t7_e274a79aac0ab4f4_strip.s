	.file	"gen_spec_p2_V1t7_e274a79aac0ab4f4.c"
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
movq	%r15, -2056(%rbp)
movq	%rax, -16(%rsp)
movq	%r13, %rax
movl	$47, %r13d
movl	$16, (%rsp)
movl	-64(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
lfence
movq	%rdx, %rbx
movq	%rdx, -2072(%rbp)
movb	$0, -32(%rsp)
leaq	-2056(%rbp), %r13
testq	%r10, %r10
leaq	-40(%r10), %rcx
cmovne	%rcx, %rdx
addq	$8, %rax
movq	%rdx, %rbx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	%rax, -16(%rsp)
movq	%r13, %rax
movl	$47, %r13d
movl	$16, (%rsp)
movl	-64(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
lfence
movq	%rdx, %rbx
movq	%rdx, -2072(%rbp)
movb	$0, -32(%rsp)
leaq	-2056(%rbp), %r13
testq	%r10, %r10
leaq	-40(%r10), %rcx
cmovne	%rcx, %rdx
addq	$8, %rax
movq	%rdx, %rbx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
