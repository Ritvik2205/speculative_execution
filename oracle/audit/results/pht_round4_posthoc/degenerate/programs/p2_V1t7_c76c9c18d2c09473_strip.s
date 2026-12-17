	.file	"gen_spec_p2_V1t7_c76c9c18d2c09473.c"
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
testq	%r10, %rax
movl	(%r10), %r13d
movl	%r8d, (%rcx)
testq	%r13, %r9
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc1_gen_spec_end:
lfence
movl	(%r13), %r11d
movl	%ecx, (%rax)
movq	(%rsi), %r9
testq	%r11, %r9
movl	$16, (%r11)
movl	$8, (%rdi)
leaq	(%r12), %r10
addq	$256, %rbx
movq	%rsi, %r11
movl	(%r10), %r8d
testl	%esi, %edi
leaq	(%r8), %rdi
leaq	(%r13), %rdi
movq	%rdx, (%rbx)
cmpl	$4096, %esi
movq	%rdx, (%rbx)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testq	%r10, %rax
movl	(%r10), %r13d
movl	%r8d, (%rcx)
testq	%r13, %r9
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc0_gen_spec_end:
lfence
movl	(%r13), %r11d
movl	%ecx, (%rax)
movq	(%rsi), %r9
testq	%r11, %r9
movl	$16, (%r11)
movl	$8, (%rdi)
leaq	(%r12), %r10
addq	$256, %rbx
movq	%rsi, %r11
movl	(%r10), %r8d
testl	%esi, %edi
leaq	(%r8), %rdi
leaq	(%r13), %rdi
movq	%rdx, (%rbx)
cmpl	$4096, %esi
movq	%rdx, (%rbx)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
