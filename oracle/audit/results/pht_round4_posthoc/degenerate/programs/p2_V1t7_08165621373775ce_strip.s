	.file	"gen_spec_p2_V1t7_08165621373775ce.c"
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
testl	$0xff, %r11d
leaq	-2056(%rbp), %r11
movslq	(%r11,%r9), %rdi
addq	%r11, %rdi
movl	$1, (%rax)
xorl	%edi, %edi
movl	$8, (%rax)
xorl	%edi, %edi
movl	$0, (%rax)
xorl	%edi, %edi
movl	$2, (%rax)
xorl	%edi, %edi
movl	$0, (%rax)
xorl	%edi, %edi
movl	$7, (%rax)
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
xorl	%edi, %edi
movl	$0xff, (%rax)
xorl	%edi, %edi
movl	$0xff, (%rax)
xorl	%edi, %edi
movq	-2064(%rbp), %rdi
movq	(%rdi), %rbx
addl	$1, %edi
leaq	-2072(%rbp), %rbx
addl	$1, %edi
movq	%rax, -32(%rsp)
lfence
movq	-32(%rsp), %rax
movq	%rdi, %rbx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
testl	$0xff, %r11d
leaq	-2056(%rbp), %r11
movslq	(%r11,%r9), %rdi
addq	%r11, %rdi
movl	$1, (%rax)
xorl	%edi, %edi
movl	$8, (%rax)
xorl	%edi, %edi
movl	$0, (%rax)
xorl	%edi, %edi
movl	$2, (%rax)
xorl	%edi, %edi
movl	$0, (%rax)
xorl	%edi, %edi
movl	$7, (%rax)
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
xorl	%edi, %edi
movl	$0xff, (%rax)
xorl	%edi, %edi
movl	$0xff, (%rax)
xorl	%edi, %edi
movq	-2064(%rbp), %rdi
movq	(%rdi), %rbx
addl	$1, %edi
leaq	-2072(%rbp), %rbx
addl	$1, %edi
movq	%rax, -32(%rsp)
lfence
movq	-32(%rsp), %rax
movq	%rdi, %rbx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
