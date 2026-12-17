	.file	"gen_spec_p2_V1t7_c76181d4482aa119.c"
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
movl	$-2, %ecx
testq	%r9, %r9
cmpq	(%r9), %r10
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc1_gen_spec_end:
movl	-16(%r9), %eax
cmpl	$31, %esi
movl	%ecx, %r9d
movl	-32(%r9), %ecx
movq	$0, -40(%r9)
movq	$0, -40(%r10)
movq	$0, -32(%r10)
movq	$0, -48(%r10)
lfence
testl	%ecx, %ecx
andl	$1, %ecx
movq	%rcx, -56(%r10)
movq	-2056(%rbp), %rcx
movq	$256, -16(%r9)
movl	$32768, -64(%r9)
movq	%rcx, -144(%r9)
leaq	-200(%r9), %rcx
movq	%rcx, -248(%r9)
movq	%rcx, %r12
movq	-2184(%rbp), %rcx
movq	$0, -48(%r9)
movq	%rcx, -200(%r9)
xorl	%ecx, %ecx
movq	$0, -224(%r9)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movl	$-2, %ecx
testq	%r9, %r9
cmpq	(%r9), %r10
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc0_gen_spec_end:
movl	-16(%r9), %eax
cmpl	$31, %esi
movl	%ecx, %r9d
movl	-32(%r9), %ecx
movq	$0, -40(%r9)
movq	$0, -40(%r10)
movq	$0, -32(%r10)
movq	$0, -48(%r10)
lfence
testl	%ecx, %ecx
andl	$1, %ecx
movq	%rcx, -56(%r10)
movq	-2056(%rbp), %rcx
movq	$256, -16(%r9)
movl	$32768, -64(%r9)
movq	%rcx, -144(%r9)
leaq	-200(%r9), %rcx
movq	%rcx, -248(%r9)
movq	%rcx, %r12
movq	-2184(%rbp), %rcx
movq	$0, -48(%r9)
movq	%rcx, -200(%r9)
xorl	%ecx, %ecx
movq	$0, -224(%r9)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
