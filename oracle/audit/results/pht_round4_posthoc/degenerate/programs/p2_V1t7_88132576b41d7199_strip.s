	.file	"gen_spec_p2_V1t7_88132576b41d7199.c"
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
movq %r15, 12(%rsp)
movl	$1, %r10d
xorl	%r12d, %r12d
movl	$9, %r13d
xorl	%r12d, %r12d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
leaq	.Lc1_C-2040(%rbp), %rax
movl	12(%rsp), %edi
movq	%rax, %rbx
testq	%rbx, %rbx
testl	%r12d, %r12d
leaq	16(%rsp), %rdi
xorl	%r9d, %r9d
leaq	32(%rsp), %r8
movl	%r10d, %ecx
xorl	%edx, %edx
movq	%rbx, %rsi
movq	stdin(%rip), %rbx
lfence
testq	%rbx, %rbx
xorl	%eax, %eax
movq	%rbp, %rdi
movq	%rax, %rbx
cmpq	%rbx, stdin(%rip)
cmpq	%rbx, stdout(%rip)
movq	%rbx, %rdi
xorl	%eax, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 12(%rsp)
movl	$1, %r10d
xorl	%r12d, %r12d
movl	$9, %r13d
xorl	%r12d, %r12d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
leaq	.Lc0_C-2040(%rbp), %rax
movl	12(%rsp), %edi
movq	%rax, %rbx
testq	%rbx, %rbx
testl	%r12d, %r12d
leaq	16(%rsp), %rdi
xorl	%r9d, %r9d
leaq	32(%rsp), %r8
movl	%r10d, %ecx
xorl	%edx, %edx
movq	%rbx, %rsi
movq	stdin(%rip), %rbx
lfence
testq	%rbx, %rbx
xorl	%eax, %eax
movq	%rbp, %rdi
movq	%rax, %rbx
cmpq	%rbx, stdin(%rip)
cmpq	%rbx, stdout(%rip)
movq	%rbx, %rdi
xorl	%eax, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
