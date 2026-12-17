	.file	"gen_spec_p2_V1t7_8d0cc9c5db1f86a6.c"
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
testl	$1, %r13d
leaq	-2056(%rbp), %r13
movslq	(%r13,%r15), %rax
addq	%r13, %rax
movl	$1, (%rbx)
xorl	%eax, %eax
movl	$16, (%rbx)
xorl	%eax, %eax
movl	$0, (%rbx)
xorl	%eax, %eax
movl	$2, (%rbx)
xorl	%eax, %eax
movl	$64, (%rbx)
xorl	%eax, %eax
movl	$7, (%rbx)
xorl	%eax, %eax
movl	$16, (%rbx)
xorl	%eax, %eax
movl	$64, (%rbx)
xorl	%eax, %eax
movq	-2064(%rbp), %rax
movq	(%rax), %rcx
addl	$1, %eax
leaq	-2072(%rbp), %rcx
cmpl	%r9d, -16(%r15)
.Lc1_gen_spec_end:
addl	$1, %eax
movq	%rbx, -32(%rsp)
movq	-32(%rsp), %rbx
movq	%rax, %rcx
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testl	$1, %r13d
leaq	-2056(%rbp), %r13
movslq	(%r13,%r15), %rax
addq	%r13, %rax
movl	$1, (%rbx)
xorl	%eax, %eax
movl	$16, (%rbx)
xorl	%eax, %eax
movl	$0, (%rbx)
xorl	%eax, %eax
movl	$2, (%rbx)
xorl	%eax, %eax
movl	$64, (%rbx)
xorl	%eax, %eax
movl	$7, (%rbx)
xorl	%eax, %eax
movl	$16, (%rbx)
xorl	%eax, %eax
movl	$64, (%rbx)
xorl	%eax, %eax
movq	-2064(%rbp), %rax
movq	(%rax), %rcx
addl	$1, %eax
leaq	-2072(%rbp), %rcx
cmpl	%r9d, -16(%r15)
.Lc0_gen_spec_end:
addl	$1, %eax
movq	%rbx, -32(%rsp)
movq	-32(%rsp), %rbx
movq	%rax, %rcx
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
