	.file	"gen_spec_p2_V1t7_6fb9abb41761710a.c"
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
movl	$1, %r9d
xorl	%r8d, %r8d
movl	$9, %r12d
xorl	%r8d, %r8d
leaq	-2064(%rbp), %rdi
movl	-24(%rsp), %eax
movq	%rdi, %r13
testq	%r13, %r13
testl	%r8d, %r8d
leaq	-32(%rsp), %rax
xorl	%ebx, %r13d
leaq	-40(%rsp), %r11
movl	%r9d, %r13d
xorl	%edi, %edx
movq	%r13, %r8
movq	-2056(%rbp), %r13
testq	%r13, %r13
xorl	%edi, %edi
movq	%rbp, %rax
movq	%rdi, %r13
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
lfence
cmpq	%r13, -2056(%rbp)
cmpq	%r13, -2096(%rbp)
movq	%r13, %rax
xorl	%edi, %edi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movl	$1, %r9d
xorl	%r8d, %r8d
movl	$9, %r12d
xorl	%r8d, %r8d
leaq	-2064(%rbp), %rdi
movl	-24(%rsp), %eax
movq	%rdi, %r13
testq	%r13, %r13
testl	%r8d, %r8d
leaq	-32(%rsp), %rax
xorl	%ebx, %r13d
leaq	-40(%rsp), %r11
movl	%r9d, %r13d
xorl	%edi, %edx
movq	%r13, %r8
movq	-2056(%rbp), %r13
testq	%r13, %r13
xorl	%edi, %edi
movq	%rbp, %rax
movq	%rdi, %r13
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
lfence
cmpq	%r13, -2056(%rbp)
cmpq	%r13, -2096(%rbp)
movq	%r13, %rax
xorl	%edi, %edi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
