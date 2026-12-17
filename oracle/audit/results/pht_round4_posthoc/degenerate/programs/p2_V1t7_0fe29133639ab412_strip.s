	.file	"gen_spec_p2_V1t7_0fe29133639ab412.c"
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
movq	%r15, (%rbp)
movq	%r11, %r13
movl	%ebx, %r11d
movq	%rcx, %rbx
movl	%r8d, %r9d
movl	%r12d, %r10d
cmpl	%r11d, %esi
movq	%r13, %rcx
cmpq	%rbx, %r13
xorl	%edi, %r12d
cmpl	$256, %r8d
movl	$15, %r8d
movq	%rbp, %r10
testl	%r8d, %ecx
xorl	%ecx, %ecx
xorl	%r11d, %r11d
xorl	%r9d, %esi
movl	$15, %ebx
movl	$1, %r8d
movq	%rbp, %r11
testq	%rdi, %rdx
orb	%r9b, -8(%rsi)
xorl	%r11d, %r11d
movq	%r13, %rcx
movl	%r11d, %ebx
movb	$-9, (%r13)
movl	$15, %edx
movl	$1, %r8d
movq	%rbp, %r12
testq	%rax, %r12
movb	$8, (%rdi)
xorl	%r8d, %edx
movl	%edx, %r8d
movq	%rbp, %rbx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
lfence
xorl	%ecx, %ecx
testl	%r12d, %ecx
xorl	%r11d, %r11d
xorl	%r11d, %r9d
movl	%r11d, %ebx
movl	$1, %r8d
movq	%rbp, %r13
testq	%rcx, %r12
orb	%r9b, -8(%rsi)
movb	$-9, (%r9)
movl	(%rbp), %r10d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, (%rbp)
movq	%r11, %r13
movl	%ebx, %r11d
movq	%rcx, %rbx
movl	%r8d, %r9d
movl	%r12d, %r10d
cmpl	%r11d, %esi
movq	%r13, %rcx
cmpq	%rbx, %r13
xorl	%edi, %r12d
cmpl	$256, %r8d
movl	$15, %r8d
movq	%rbp, %r10
testl	%r8d, %ecx
xorl	%ecx, %ecx
xorl	%r11d, %r11d
xorl	%r9d, %esi
movl	$15, %ebx
movl	$1, %r8d
movq	%rbp, %r11
testq	%rdi, %rdx
orb	%r9b, -8(%rsi)
xorl	%r11d, %r11d
movq	%r13, %rcx
movl	%r11d, %ebx
movb	$-9, (%r13)
movl	$15, %edx
movl	$1, %r8d
movq	%rbp, %r12
testq	%rax, %r12
movb	$8, (%rdi)
xorl	%r8d, %edx
movl	%edx, %r8d
movq	%rbp, %rbx
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
lfence
xorl	%ecx, %ecx
testl	%r12d, %ecx
xorl	%r11d, %r11d
xorl	%r11d, %r9d
movl	%r11d, %ebx
movl	$1, %r8d
movq	%rbp, %r13
testq	%rcx, %r12
orb	%r9b, -8(%rsi)
movb	$-9, (%r9)
movl	(%rbp), %r10d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
