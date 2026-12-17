	.file	"gen_spec_p2_V1t7_619fe81ea4344bae.c"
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
movq %r15, 0(%rbp)
movq	%rcx, %r13
movl	%r8d, %ecx
movq	%r9, %r8
movl	%esi, %r12d
movl	%edx, %ebx
cmpl	%ecx, %edx
movq	%r13, %r9
cmpq	%r8, %r13
xorl	%edx, %edx
cmpl	$126, %ebx
movl	$15, %esi
movq	%rbp, %rdi
testl	%eax, %eax
xorl	%r9d, %r9d
xorl	%ecx, %ecx
xorl	%edx, %edx
movl	$15, %r8d
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
orb	%r12b, 1(%rax)
xorl	%ecx, %ecx
movq	%r13, %r9
movl	%ebx, %r8d
movb	$-9, (%rax)
movl	$15, %edx
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
movb	$-119, (%rax)
xorl	%eax, %eax
movq	-8(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
movl	%ebx, %esi
movq	%rbp, %rdi
xorl	%r9d, %r9d
testl	%eax, %eax
xorl	%ecx, %ecx
lfence
xorl	%edx, %edx
movl	%ebx, %r8d
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
orb	%r12b, 1(%rax)
movb	$-9, (%rax)
movl	0(%rbp), %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 0(%rbp)
movq	%rcx, %r13
movl	%r8d, %ecx
movq	%r9, %r8
movl	%esi, %r12d
movl	%edx, %ebx
cmpl	%ecx, %edx
movq	%r13, %r9
cmpq	%r8, %r13
xorl	%edx, %edx
cmpl	$126, %ebx
movl	$15, %esi
movq	%rbp, %rdi
testl	%eax, %eax
xorl	%r9d, %r9d
xorl	%ecx, %ecx
xorl	%edx, %edx
movl	$15, %r8d
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
orb	%r12b, 1(%rax)
xorl	%ecx, %ecx
movq	%r13, %r9
movl	%ebx, %r8d
movb	$-9, (%rax)
movl	$15, %edx
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
movb	$-119, (%rax)
xorl	%eax, %eax
movq	-8(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
movl	%ebx, %esi
movq	%rbp, %rdi
xorl	%r9d, %r9d
testl	%eax, %eax
xorl	%ecx, %ecx
lfence
xorl	%edx, %edx
movl	%ebx, %r8d
movl	$1, %esi
movq	%rbp, %rdi
testq	%rax, %rax
orb	%r12b, 1(%rax)
movb	$-9, (%rax)
movl	0(%rbp), %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
