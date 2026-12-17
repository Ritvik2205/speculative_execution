	.file	"gen_spec_p2_V1t7_00c1514a39c24ff2.c"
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
cmpl	$64, %r13d
cmpl	$1, -8(%r15)
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc1_gen_spec_end:
lfence
movq	-16(%r15), %r13
movl	(%r15), %edi
xorl	%ebx, %ebx
movq	%rdi, %r8
cmpq	%rbp, %rdi
movl	%edi, %ebx
movq	%rbp, %r8
addq	%r8, %r13
addq	%rdi, -24(%r15)
movl	%ebx, (%r15)
movq	%r13, -16(%r15)
movq	%rbp, %r8
addq	%r13, %r8
movq	$-1, %r13
movq	%r15, %r10
cmpl	$-1, %r13d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpl	$64, %r13d
cmpl	$1, -8(%r15)
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc0_gen_spec_end:
lfence
movq	-16(%r15), %r13
movl	(%r15), %edi
xorl	%ebx, %ebx
movq	%rdi, %r8
cmpq	%rbp, %rdi
movl	%edi, %ebx
movq	%rbp, %r8
addq	%r8, %r13
addq	%rdi, -24(%r15)
movl	%ebx, (%r15)
movq	%r13, -16(%r15)
movq	%rbp, %r8
addq	%r13, %r8
movq	$-1, %r13
movq	%r15, %r10
cmpl	$-1, %r13d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
