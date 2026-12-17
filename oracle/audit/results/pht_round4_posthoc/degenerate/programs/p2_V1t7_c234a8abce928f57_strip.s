	.file	"gen_spec_p2_V1t7_c234a8abce928f57.c"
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
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
movq	%r15, %rdx
cmpl	$4096, -8(%r15)
lfence
movl	$-1, %r13d
movl	-16(%r15), %ebx
testl	%ebx, %ebx
movl	-24(%rdx), %r13d
testl	%r13d, %r13d
cmpl	$-5, %r13d
movl	-32(%rdx), %r13d
testl	%r13d, %r13d
movl	-40(%rdx), %r13d
movq	-48(%rdx), %r9
movq	-56(%rdx), %r12
cmpq	%r12, %r9
leaq	-64(%r9), %r13
movq	%r13, -48(%rdx)
movq	-136(%rdx), %r13
subq	$1, %r13
movq	%r13, -216(%rdx)
movl	$0, -128(%rdx)
movq	-56(%rdx), %r13
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
movq	%r15, %rdx
cmpl	$4096, -8(%r15)
lfence
movl	$-1, %r13d
movl	-16(%r15), %ebx
testl	%ebx, %ebx
movl	-24(%rdx), %r13d
testl	%r13d, %r13d
cmpl	$-5, %r13d
movl	-32(%rdx), %r13d
testl	%r13d, %r13d
movl	-40(%rdx), %r13d
movq	-48(%rdx), %r9
movq	-56(%rdx), %r12
cmpq	%r12, %r9
leaq	-64(%r9), %r13
movq	%r13, -48(%rdx)
movq	-136(%rdx), %r13
subq	$1, %r13
movq	%r13, -216(%rdx)
movl	$0, -128(%rdx)
movq	-56(%rdx), %r13
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
