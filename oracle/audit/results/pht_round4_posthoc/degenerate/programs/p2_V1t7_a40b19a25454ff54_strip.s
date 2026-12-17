	.file	"gen_spec_p2_V1t7_a40b19a25454ff54.c"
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
movq	%r15, -8(%rsp)
movq	%rbp, %r13
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
movl	-16(%rsp), %edx
movq	-32(%rsp), %rdx
movq	-40(%rsp), %rbx
cmpl	$-1, %eax
testl	%r9d, %r9d
movl	-8(%rsp), %r13d
testl	%r13d, %r13d
movl	-48(%rsp), %ebx
movq	-56(%rsp), %r13
testl	%ebx, %ebx
lfence
movl	-64(%rsp), %eax
testl	%eax, %eax
cmpq	%rbp, %rcx
cmpb	$13, -248(%rbp)
cmpb	$10, (%rbp)
testb	$8, -216(%rsi)
movl	-48(%rsp), %eax
subl	$1, %eax
cmpl	$1, %eax
cmpl	$2, -128(%rsp)
cmpq	%rbp, %rcx
movzbl	(%rbp), %eax
andl	$-64, %eax
cmpb	$1, %al
cmpq	%rbp, %rcx
movl	$-1, %edx
movq	-136(%rsp), %rcx
movl	%edx, %ecx
testq	%r11, %rdx
movq	(%r10), %rax
movq	-240(%rsp), %rbx
movq	%rax, -200(%rsp)
movq	-232(%rsp), %r8
testq	%r11, %rax
movl	%ecx, %edx
movq	-144(%rsp), %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rbp, %r13
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
movl	-16(%rsp), %edx
movq	-32(%rsp), %rdx
movq	-40(%rsp), %rbx
cmpl	$-1, %eax
testl	%r9d, %r9d
movl	-8(%rsp), %r13d
testl	%r13d, %r13d
movl	-48(%rsp), %ebx
movq	-56(%rsp), %r13
testl	%ebx, %ebx
lfence
movl	-64(%rsp), %eax
testl	%eax, %eax
cmpq	%rbp, %rcx
cmpb	$13, -248(%rbp)
cmpb	$10, (%rbp)
testb	$8, -216(%rsi)
movl	-48(%rsp), %eax
subl	$1, %eax
cmpl	$1, %eax
cmpl	$2, -128(%rsp)
cmpq	%rbp, %rcx
movzbl	(%rbp), %eax
andl	$-64, %eax
cmpb	$1, %al
cmpq	%rbp, %rcx
movl	$-1, %edx
movq	-136(%rsp), %rcx
movl	%edx, %ecx
testq	%r11, %rdx
movq	(%r10), %rax
movq	-240(%rsp), %rbx
movq	%rax, -200(%rsp)
movq	-232(%rsp), %r8
testq	%r11, %rax
movl	%ecx, %edx
movq	-144(%rsp), %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
