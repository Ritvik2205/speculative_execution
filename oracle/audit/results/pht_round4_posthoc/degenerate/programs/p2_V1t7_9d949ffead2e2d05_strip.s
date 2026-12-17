	.file	"gen_spec_p2_V1t7_9d949ffead2e2d05.c"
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
movq	%r15, %rcx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
lfence
movq	%rdx, %rbx
leaq	-2056(%rbp), %rax
movl	$-2, %r10d
movq	%r9, -16(%rsp)
movl	%edi, %r9d
movl	$-2, (%rdx)
movl	(%r15), %r10d
movl	$1, %edx
cmpl	$1, %edi
subl	$1, %r9d
cmpl	$1, %edi
orl	%edx, %edi
andl	$1, %r8d
leaq	-16(%rcx,%r13), %r15
movq	%r12, %r15
movl	(%rcx), %esi
cmpl	$56, %esi
cmpl	$28, %r13d
subl	$29, %r10d
cmpl	$27, %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, %rcx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
lfence
movq	%rdx, %rbx
leaq	-2056(%rbp), %rax
movl	$-2, %r10d
movq	%r9, -16(%rsp)
movl	%edi, %r9d
movl	$-2, (%rdx)
movl	(%r15), %r10d
movl	$1, %edx
cmpl	$1, %edi
subl	$1, %r9d
cmpl	$1, %edi
orl	%edx, %edi
andl	$1, %r8d
leaq	-16(%rcx,%r13), %r15
movq	%r12, %r15
movl	(%rcx), %esi
cmpl	$56, %esi
cmpl	$28, %r13d
subl	$29, %r10d
cmpl	$27, %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
