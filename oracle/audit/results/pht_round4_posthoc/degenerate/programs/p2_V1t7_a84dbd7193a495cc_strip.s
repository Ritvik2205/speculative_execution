	.file	"gen_spec_p2_V1t7_a84dbd7193a495cc.c"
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
testq	%rdi, %rdi
movl	-16(%r8), %ecx
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc1_gen_spec_end:
movl	%ecx, (%rdi)
testq	%r10, %r10
lfence
movl	-24(%r8), %ecx
movl	%ecx, (%r10)
movq	-8(%rsp), %rcx
testq	%rcx, %rcx
movl	$0, (%rcx)
movl	$0, -32(%r8)
leaq	-40(%r8), %rdx
movq	%r8, %rdx
movl	-32(%r8), %ecx
testl	%ecx, %ecx
leaq	-40(%r8), %rcx
leaq	-8(%r8), %rdi
movq	%rcx, (%rsp)
cmpl	$4, %eax
movq	%rdx, -48(%r8)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
testq	%rdi, %rdi
movl	-16(%r8), %ecx
movq	-8(%r15), %r10
testq	%r10, %r10
.Lc0_gen_spec_end:
movl	%ecx, (%rdi)
testq	%r10, %r10
lfence
movl	-24(%r8), %ecx
movl	%ecx, (%r10)
movq	-8(%rsp), %rcx
testq	%rcx, %rcx
movl	$0, (%rcx)
movl	$0, -32(%r8)
leaq	-40(%r8), %rdx
movq	%r8, %rdx
movl	-32(%r8), %ecx
testl	%ecx, %ecx
leaq	-40(%r8), %rcx
leaq	-8(%r8), %rdi
movq	%rcx, (%rsp)
cmpl	$4, %eax
movq	%rdx, -48(%r8)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
