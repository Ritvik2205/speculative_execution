	.file	"gen_spec_p2_V1t7_a9c52d8ac343ae87.c"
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
movl	-16(%r12), %r10d
movl	%eax, %ebx
cmpl	$0, (%r15)
.Lc1_gen_spec_end:
testl	%r10d, %r10d
lfence
movl	-24(%r12), %r8d
testl	%r8d, %r8d
cmpl	$127, %ebx
movq	-32(%r12), %rax
movl	%ebx, %r8d
movzbl	(%rax,%r8), %r8d
xorl	%ebx, %r8d
cmpl	$127, %ebx
cmpl	$32, %r8d
movl	$32, %r8d
cmpl	$256, %ebx
movq	-2056(%rbp), %r8
movl	-40(%r8), %r12d
addl	%ebx, %r12d
movl	%r12d, %r8d
xorl	%ebx, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movl	-16(%r12), %r10d
movl	%eax, %ebx
cmpl	$0, (%r15)
.Lc0_gen_spec_end:
testl	%r10d, %r10d
lfence
movl	-24(%r12), %r8d
testl	%r8d, %r8d
cmpl	$127, %ebx
movq	-32(%r12), %rax
movl	%ebx, %r8d
movzbl	(%rax,%r8), %r8d
xorl	%ebx, %r8d
cmpl	$127, %ebx
cmpl	$32, %r8d
movl	$32, %r8d
cmpl	$256, %ebx
movq	-2056(%rbp), %r8
movl	-40(%r8), %r12d
addl	%ebx, %r12d
movl	%r12d, %r8d
xorl	%ebx, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
