	.file	"gen_spec_p2_V1t7_794a944364eb58c9.c"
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
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc1_gen_spec_end:
testq	%rdx, %rdx
movl	-8(%r9), %r10d
lfence
movl	%r10d, (%rdx)
testq	%r15, %r15
movl	-16(%r9), %r10d
movl	%r10d, (%r15)
movq	-24(%rsp), %r10
testq	%r10, %r10
movl	$0, (%r10)
movl	$0, -32(%r9)
leaq	-40(%r9), %rbx
movq	%r9, %rbx
movl	-32(%r9), %r10d
testl	%r10d, %r10d
leaq	-40(%r9), %r10
leaq	-24(%r9), %r11
movq	%r10, (%rsp)
cmpl	$4, %esi
movq	%r13, -48(%r9)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc0_gen_spec_end:
testq	%rdx, %rdx
movl	-8(%r9), %r10d
lfence
movl	%r10d, (%rdx)
testq	%r15, %r15
movl	-16(%r9), %r10d
movl	%r10d, (%r15)
movq	-24(%rsp), %r10
testq	%r10, %r10
movl	$0, (%r10)
movl	$0, -32(%r9)
leaq	-40(%r9), %rbx
movq	%r9, %rbx
movl	-32(%r9), %r10d
testl	%r10d, %r10d
leaq	-40(%r9), %r10
leaq	-24(%r9), %r11
movq	%r10, (%rsp)
cmpl	$4, %esi
movq	%r13, -48(%r9)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
