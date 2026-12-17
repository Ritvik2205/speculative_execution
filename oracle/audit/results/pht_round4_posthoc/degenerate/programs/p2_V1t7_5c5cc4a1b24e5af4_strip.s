	.file	"gen_spec_p2_V1t7_5c5cc4a1b24e5af4.c"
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
testl	$32, %eax
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc1_gen_spec_end:
leaq	-2056(%rbp), %rax
movslq	(%rax,%r11), %r13
addq	%rax, %r13
movl	$1, (%r15)
xorl	%r13d, %r13d
movl	$16, (%r15)
lfence
xorl	%r13d, %r13d
movl	$0, (%r15)
xorl	%r13d, %r13d
movl	$2, (%r15)
xorl	%r13d, %r13d
movl	$0xff, (%r15)
xorl	%r13d, %r13d
movl	$7, (%r15)
xorl	%r13d, %r13d
movl	$16, (%r15)
xorl	%r13d, %r13d
movl	$8, (%r15)
xorl	%r13d, %r13d
movq	-2064(%rbp), %r13
movq	(%r13), %r8
addl	$1, %r13d
leaq	-2072(%rbp), %r8
addl	$1, %r13d
movq	%r15, -32(%rsp)
movq	-32(%rsp), %r15
movq	%r13, %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testl	$32, %eax
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc0_gen_spec_end:
leaq	-2056(%rbp), %rax
movslq	(%rax,%r11), %r13
addq	%rax, %r13
movl	$1, (%r15)
xorl	%r13d, %r13d
movl	$16, (%r15)
lfence
xorl	%r13d, %r13d
movl	$0, (%r15)
xorl	%r13d, %r13d
movl	$2, (%r15)
xorl	%r13d, %r13d
movl	$0xff, (%r15)
xorl	%r13d, %r13d
movl	$7, (%r15)
xorl	%r13d, %r13d
movl	$16, (%r15)
xorl	%r13d, %r13d
movl	$8, (%r15)
xorl	%r13d, %r13d
movq	-2064(%rbp), %r13
movq	(%r13), %r8
addl	$1, %r13d
leaq	-2072(%rbp), %r8
addl	$1, %r13d
movq	%r15, -32(%rsp)
movq	-32(%rsp), %r15
movq	%r13, %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
