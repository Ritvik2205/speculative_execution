	.file	"gen_spec_p2_V1t7_51f266d4964c9103.c"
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
movl	$-2, %r10d
testq	%rcx, %rcx
cmpq	(%rcx), %r8
movl	-16(%rcx), %ebx
cmpl	$31, %edi
movl	%r10d, %ecx
movl	-32(%rcx), %r10d
movq	$0, -40(%rcx)
movq	$0, -40(%r8)
movq	$0, -32(%r8)
movq	$0, -48(%r8)
testl	%r10d, %r10d
andl	$1, %r10d
movq	%r10, -56(%r8)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
movq	-2112(%rbp), %r10
movq	$16, -16(%rcx)
lfence
movl	$32768, -240(%rcx)
movq	%r10, -136(%rcx)
leaq	-192(%rcx), %r10
movq	%r10, -168(%rcx)
movq	%r10, %r9
movq	-2056(%rbp), %r10
movq	$0, -48(%rcx)
movq	%r10, -168(%rcx)
xorl	%r10d, %r10d
movq	$0, -208(%rcx)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movl	$-2, %r10d
testq	%rcx, %rcx
cmpq	(%rcx), %r8
movl	-16(%rcx), %ebx
cmpl	$31, %edi
movl	%r10d, %ecx
movl	-32(%rcx), %r10d
movq	$0, -40(%rcx)
movq	$0, -40(%r8)
movq	$0, -32(%r8)
movq	$0, -48(%r8)
testl	%r10d, %r10d
andl	$1, %r10d
movq	%r10, -56(%r8)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
movq	-2112(%rbp), %r10
movq	$16, -16(%rcx)
lfence
movl	$32768, -240(%rcx)
movq	%r10, -136(%rcx)
leaq	-192(%rcx), %r10
movq	%r10, -168(%rcx)
movq	%r10, %r9
movq	-2056(%rbp), %r10
movq	$0, -48(%rcx)
movq	%r10, -168(%rcx)
xorl	%r10d, %r10d
movq	$0, -208(%rcx)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
