	.file	"gen_spec_p2_V1t7_e4f46b94b51f09a2.c"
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
movq	%rcx, %rax
testl	%r13d, %r13d
movl	-16(%rsp), %r13d
addl	$1, %r13d
leaq	-24(%r8), %rdi
cmpq	$0, -32(%r15)
.Lc1_gen_spec_end:
cmpl	$1, %r13d
movq	-8(%rsp), %rdi
leaq	-8(%r8), %rdi
lfence
cmpl	$256, %eax
cmpl	$8, %eax
leaq	-24(%r8), %rdi
cmpl	$32, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rcx, %rax
testl	%r13d, %r13d
movl	-16(%rsp), %r13d
addl	$1, %r13d
leaq	-24(%r8), %rdi
cmpq	$0, -32(%r15)
.Lc0_gen_spec_end:
cmpl	$1, %r13d
movq	-8(%rsp), %rdi
leaq	-8(%r8), %rdi
lfence
cmpl	$256, %eax
cmpl	$8, %eax
leaq	-24(%r8), %rdi
cmpl	$32, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
