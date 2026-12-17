	.file	"gen_spec_p2_V1t7_910057853e5d012b.c"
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
testq	%r11, %r11
movq	%r11, %rdi
movq	-16(%r11), %rsi
movq	-24(%r11), %r11
testq	%r13, %r13
movq	-24(%rdi), %r8
movq	%rdi, %rsi
movq	%r13, %r11
movq	-16(%rdi), %rsi
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
movl	$4096, %r11d
lfence
movq	$0, -32(%rbp)
testq	%r13, %r13
movq	-40(%rdi), %rsi
leaq	-48(%r13), %r11
movq	%r13, %rax
andq	$-8, %r11
movq	(%rsi), %r8
subq	%r11, %rax
movq	%r8, (%r13)
movq	-56(%rsi), %r8
subq	%rax, %rsi
addl	$8, %eax
shrl	$3, %eax
movq	%r8, -56(%r13)
movq	$1, -64(%r13)
movq	%r13, -40(%rbp)
movq	%rbp, %r13
orl	$0, -8(%rbp)
movq	-16(%rdi), %rsi
movq	%rbp, %r11
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
testq	%r11, %r11
movq	%r11, %rdi
movq	-16(%r11), %rsi
movq	-24(%r11), %r11
testq	%r13, %r13
movq	-24(%rdi), %r8
movq	%rdi, %rsi
movq	%r13, %r11
movq	-16(%rdi), %rsi
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
movl	$4096, %r11d
lfence
movq	$0, -32(%rbp)
testq	%r13, %r13
movq	-40(%rdi), %rsi
leaq	-48(%r13), %r11
movq	%r13, %rax
andq	$-8, %r11
movq	(%rsi), %r8
subq	%r11, %rax
movq	%r8, (%r13)
movq	-56(%rsi), %r8
subq	%rax, %rsi
addl	$8, %eax
shrl	$3, %eax
movq	%r8, -56(%r13)
movq	$1, -64(%r13)
movq	%r13, -40(%rbp)
movq	%rbp, %r13
orl	$0, -8(%rbp)
movq	-16(%rdi), %rsi
movq	%rbp, %r11
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
