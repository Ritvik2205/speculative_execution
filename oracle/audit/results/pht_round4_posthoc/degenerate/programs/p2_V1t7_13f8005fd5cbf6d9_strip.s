	.file	"gen_spec_p2_V1t7_13f8005fd5cbf6d9.c"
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
movq	%rdx, %r9
movq	%rax, -16(%rsp)
movq	%r10, %rax
addq	$3, %rsi
cmpq	$32, %rsi
movq	%rsp, %rdi
movq	%r9, %rdi
movl	$1024, %r11d
leaq	-2072(%rbp), %rsi
leaq	-2080(%rbp), %rdi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movl	$1, %r9d
movq	%rdi, %rdx
lfence
movl	$1024, %r10d
xorl	%esi, %esi
leaq	-2056(%rbp), %r10
movq	%r9, %rdx
testq	%rsi, %rsi
movq	%rax, %r10
movq	%rdi, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	%rdx, %r9
movq	%rax, -16(%rsp)
movq	%r10, %rax
addq	$3, %rsi
cmpq	$32, %rsi
movq	%rsp, %rdi
movq	%r9, %rdi
movl	$1024, %r11d
leaq	-2072(%rbp), %rsi
leaq	-2080(%rbp), %rdi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movl	$1, %r9d
movq	%rdi, %rdx
lfence
movl	$1024, %r10d
xorl	%esi, %esi
leaq	-2056(%rbp), %r10
movq	%r9, %rdx
testq	%rsi, %rsi
movq	%rax, %r10
movq	%rdi, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
