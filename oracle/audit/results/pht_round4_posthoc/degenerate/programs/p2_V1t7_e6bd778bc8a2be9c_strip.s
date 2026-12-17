	.file	"gen_spec_p2_V1t7_e6bd778bc8a2be9c.c"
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
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc1_gen_spec_end:
movq	%r15, -8(%rbp)
lfence
cmpq	(%rbp), %rcx
movl	-16(%rbp), %r9d
cmpl	$31, %r8d
movq	-16(%rsp), %r9
movl	-16(%rcx), %r8d
testl	%r9d, %esi
movl	-8(%rbp), %r11d
cmpl	$7, %eax
cmpl	$0, %r9d
movq	-32(%rbp), %rdi
movl	%ecx, %r8d
andl	$-8, %ecx
movl	$1, -16(%rbp)
andl	$7, %r8d
movl	%ebx, -8(%rbp)
shrq	%r8, %r9
movq	%r12, -32(%rbp)
movq	%r11, %r9
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc0_gen_spec_end:
movq	%r15, -8(%rbp)
lfence
cmpq	(%rbp), %rcx
movl	-16(%rbp), %r9d
cmpl	$31, %r8d
movq	-16(%rsp), %r9
movl	-16(%rcx), %r8d
testl	%r9d, %esi
movl	-8(%rbp), %r11d
cmpl	$7, %eax
cmpl	$0, %r9d
movq	-32(%rbp), %rdi
movl	%ecx, %r8d
andl	$-8, %ecx
movl	$1, -16(%rbp)
andl	$7, %r8d
movl	%ebx, -8(%rbp)
shrq	%r8, %r9
movq	%r12, -32(%rbp)
movq	%r11, %r9
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
