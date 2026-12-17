	.file	"gen_spec_p2_V1t7_175df2e5be0c592b.c"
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
movq	%r15, -2056(%rbp)
movq	%r9, %rbx
movq	%r8, -16(%rsp)
movq	%rsi, %r8
addq	$3, %rdx
cmpq	$16, %rdx
movq	%rsp, %r13
movq	%rbx, %rax
movl	$1024, %r9d
leaq	-2072(%rbp), %rdx
leaq	-2056(%rbp), %rax
cmpl	$256, -8(%r15)
.Lc1_gen_spec_end:
movl	$1, %esi
movq	%r13, %r9
movl	$1024, %esi
xorl	%edx, %edx
leaq	-2080(%rbp), %rsi
movq	%rbx, %r9
testq	%rdx, %rdx
movq	%r8, %rsi
movq	%r13, %r9
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	%r9, %rbx
movq	%r8, -16(%rsp)
movq	%rsi, %r8
addq	$3, %rdx
cmpq	$16, %rdx
movq	%rsp, %r13
movq	%rbx, %rax
movl	$1024, %r9d
leaq	-2072(%rbp), %rdx
leaq	-2056(%rbp), %rax
cmpl	$256, -8(%r15)
.Lc0_gen_spec_end:
movl	$1, %esi
movq	%r13, %r9
movl	$1024, %esi
xorl	%edx, %edx
leaq	-2080(%rbp), %rsi
movq	%rbx, %r9
testq	%rdx, %rdx
movq	%r8, %rsi
movq	%r13, %r9
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
