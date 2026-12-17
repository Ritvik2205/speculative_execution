	.file	"gen_spec_p2_V1t7_7179b3fcf4d14ff3.c"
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
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc1_gen_spec_end:
lfence
xorl	%edi, %edi
movl	$9, %r13d
xorl	%edi, %edi
leaq	-2056(%rbp), %r12
movl	-16(%rsp), %ecx
movq	%r12, %rax
testq	%rax, %rax
testl	%edi, %edi
leaq	-24(%rsp), %rcx
xorl	%r9d, %esi
leaq	-32(%rsp), %rbx
movl	%r9d, %eax
xorl	%esi, %eax
movq	%rax, %r12
movq	-2088(%rbp), %rax
testq	%rax, %rax
xorl	%r12d, %r12d
movq	%rbp, %rcx
movq	%r12, %rax
cmpq	%rax, -2088(%rbp)
cmpq	%rax, -2096(%rbp)
movq	%rax, %rcx
xorl	%r12d, %r12d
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
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc0_gen_spec_end:
lfence
xorl	%edi, %edi
movl	$9, %r13d
xorl	%edi, %edi
leaq	-2056(%rbp), %r12
movl	-16(%rsp), %ecx
movq	%r12, %rax
testq	%rax, %rax
testl	%edi, %edi
leaq	-24(%rsp), %rcx
xorl	%r9d, %esi
leaq	-32(%rsp), %rbx
movl	%r9d, %eax
xorl	%esi, %eax
movq	%rax, %r12
movq	-2088(%rbp), %rax
testq	%rax, %rax
xorl	%r12d, %r12d
movq	%rbp, %rcx
movq	%r12, %rax
cmpq	%rax, -2088(%rbp)
cmpq	%rax, -2096(%rbp)
movq	%rax, %rcx
xorl	%r12d, %r12d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
