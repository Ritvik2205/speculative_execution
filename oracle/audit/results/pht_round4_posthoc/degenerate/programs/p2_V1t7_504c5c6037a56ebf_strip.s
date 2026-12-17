	.file	"gen_spec_p2_V1t7_504c5c6037a56ebf.c"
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
movq	%r15, -8(%rbp)
cmpq	(%rbp), %r8
movl	-8(%rbp), %r9d
cmpl	$31, %r12d
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
lfence
movq	-8(%rsp), %r9
movl	-8(%r8), %edx
testl	%r11d, %ecx
movl	-24(%rbp), %r10d
cmpl	$7, %r9d
cmpl	$8, %r9d
movq	-32(%rbp), %r13
movl	%edx, %r12d
andl	$-8, %ebx
movl	$1, -8(%rbp)
andl	$7, %r12d
movl	%ecx, -24(%rbp)
shrq	%r12, %r13
movq	%rax, -32(%rbp)
movq	%rax, %r9
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
cmpq	(%rbp), %r8
movl	-8(%rbp), %r9d
cmpl	$31, %r12d
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
lfence
movq	-8(%rsp), %r9
movl	-8(%r8), %edx
testl	%r11d, %ecx
movl	-24(%rbp), %r10d
cmpl	$7, %r9d
cmpl	$8, %r9d
movq	-32(%rbp), %r13
movl	%edx, %r12d
andl	$-8, %ebx
movl	$1, -8(%rbp)
andl	$7, %r12d
movl	%ecx, -24(%rbp)
shrq	%r12, %r13
movq	%rax, -32(%rbp)
movq	%rax, %r9
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
