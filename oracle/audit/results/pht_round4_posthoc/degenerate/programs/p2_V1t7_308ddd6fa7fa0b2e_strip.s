	.file	"gen_spec_p2_V1t7_308ddd6fa7fa0b2e.c"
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
movq	%rcx, -8(%rsp)
movq	%rbx, %rcx
movl	$47, %ebx
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc1_gen_spec_end:
lfence
movl	$256, (%rsp)
movq	%rdi, %r9
movq	%rdi, -2064(%rbp)
movb	$0, -24(%rsp)
leaq	-2080(%rbp), %rbx
testq	%r15, %r15
leaq	-40(%r15), %r8
cmovne	%r8, %rdi
addq	$8, %rcx
movq	%rdi, %r9
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rcx, -8(%rsp)
movq	%rbx, %rcx
movl	$47, %ebx
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc0_gen_spec_end:
lfence
movl	$256, (%rsp)
movq	%rdi, %r9
movq	%rdi, -2064(%rbp)
movb	$0, -24(%rsp)
leaq	-2080(%rbp), %rbx
testq	%r15, %r15
leaq	-40(%r15), %r8
cmovne	%r8, %rdi
addq	$8, %rcx
movq	%rdi, %r9
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
