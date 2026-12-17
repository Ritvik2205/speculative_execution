	.file	"gen_spec_p2_V1t7_fe19696b31cdba61.c"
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
movq	%r15, (%rsp)
movl	$8, %r8d
movq	%rbx, %rdx
movq	-8(%rbx), %rbx
movq	%r12, -16(%rsp)
movq	%rsi, %r12
movq	%rsp, %rsi
cmpl	$8, %ecx
movq	$0, (%r12)
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc1_gen_spec_end:
movq	-8(%rdx), %rbx
lfence
movq	%rbp, %rdi
negl	%esi
sbbl	%r9d, %esi
movq	-16(%rsp), %rsi
movq	(%rsp), %rbx
movq	%r8, (%r12)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, (%rsp)
movl	$8, %r8d
movq	%rbx, %rdx
movq	-8(%rbx), %rbx
movq	%r12, -16(%rsp)
movq	%rsi, %r12
movq	%rsp, %rsi
cmpl	$8, %ecx
movq	$0, (%r12)
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc0_gen_spec_end:
movq	-8(%rdx), %rbx
lfence
movq	%rbp, %rdi
negl	%esi
sbbl	%r9d, %esi
movq	-16(%rsp), %rsi
movq	(%rsp), %rbx
movq	%r8, (%r12)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
