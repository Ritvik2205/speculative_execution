	.file	"gen_spec_p2_V1t7_e8f5d1b9676081bd.c"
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
movq	%rcx, %rdi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movq	(%r15), %r9
movq	%r15, %rcx
lfence
addq	$2, %r9
cmpq	$1, %r9
movq	-16(%rdi), %r9
subl	$1, -24(%rdi)
testq	%r9, %r9
movq	-8(%rdi), %rcx
addq	%rbp, %rcx
movq	$0, -32(%rcx)
movq	-40(%rdi), %r9
movq	$-2, (%rcx)
cmpq	%rcx, -32(%rdi)
cmpq	%r9, %rcx
movq	-16(%rcx), %r11
movq	-8(%rcx), %r9
movq	%r9, -8(%r11)
movq	%r11, -16(%r9)
xorl	%r9d, %r9d
movq	-8(%rcx), %r9
movq	$0, -16(%r9)
movq	%r9, -40(%rdi)
cmpq	%r9, %rcx
movq	-16(%rcx), %r9
movq	$0, -8(%r9)
movq	%r9, -32(%rdi)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rcx, %rdi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movq	(%r15), %r9
movq	%r15, %rcx
lfence
addq	$2, %r9
cmpq	$1, %r9
movq	-16(%rdi), %r9
subl	$1, -24(%rdi)
testq	%r9, %r9
movq	-8(%rdi), %rcx
addq	%rbp, %rcx
movq	$0, -32(%rcx)
movq	-40(%rdi), %r9
movq	$-2, (%rcx)
cmpq	%rcx, -32(%rdi)
cmpq	%r9, %rcx
movq	-16(%rcx), %r11
movq	-8(%rcx), %r9
movq	%r9, -8(%r11)
movq	%r11, -16(%r9)
xorl	%r9d, %r9d
movq	-8(%rcx), %r9
movq	$0, -16(%r9)
movq	%r9, -40(%rdi)
cmpq	%r9, %rcx
movq	-16(%rcx), %r9
movq	$0, -8(%r9)
movq	%r9, -32(%rdi)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
