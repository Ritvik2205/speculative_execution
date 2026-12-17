	.file	"gen_spec_p2_V1t7_427e2bcadd845dd7.c"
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
movq	%r10, %rbx
movq	%r8, %rdx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
lfence
leaq	-2056(%rbp), %r12
movl	$-2, %r9d
movq	%r9, -16(%rsp)
movl	%r8d, %eax
movl	$-2, (%r8)
movl	(%r10), %ecx
movl	$1, %r8d
cmpl	$1, %r10d
subl	$8, %ebx
cmpl	$1, %r11d
orl	%ecx, %r13d
andl	$1, %r13d
leaq	-16(%rbx,%r11), %r10
movq	%rdx, %r10
movl	(%r8), %r10d
cmpl	$56, %ebx
cmpl	$28, %r11d
subl	$29, %r13d
cmpl	$27, %edi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	%r10, %rbx
movq	%r8, %rdx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
lfence
leaq	-2056(%rbp), %r12
movl	$-2, %r9d
movq	%r9, -16(%rsp)
movl	%r8d, %eax
movl	$-2, (%r8)
movl	(%r10), %ecx
movl	$1, %r8d
cmpl	$1, %r10d
subl	$8, %ebx
cmpl	$1, %r11d
orl	%ecx, %r13d
andl	$1, %r13d
leaq	-16(%rbx,%r11), %r10
movq	%rdx, %r10
movl	(%r8), %r10d
cmpl	$56, %ebx
cmpl	$28, %r11d
subl	$29, %r13d
cmpl	$27, %edi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
