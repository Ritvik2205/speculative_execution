	.file	"gen_spec_p2_V1t7_bb1800031b995b77.c"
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
cmpl	$256, -8(%r15)
.Lc1_gen_spec_end:
movl	%ecx, %r10d
movq	%rcx, -8(%rsp)
movl	-16(%rsp), %ecx
lfence
testq	%r12, %r12
testq	%rax, %rax
cmpl	$8, %r13d
movq	%r11, %rdi
testq	%rdi, %r13
movl	%edi, %r9d
cmpl	$4, %esi
cmpl	$16, %ecx
testl	%ecx, %ecx
movl	$30, %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpl	$256, -8(%r15)
.Lc0_gen_spec_end:
movl	%ecx, %r10d
movq	%rcx, -8(%rsp)
movl	-16(%rsp), %ecx
lfence
testq	%r12, %r12
testq	%rax, %rax
cmpl	$8, %r13d
movq	%r11, %rdi
testq	%rdi, %r13
movl	%edi, %r9d
cmpl	$4, %esi
cmpl	$16, %ecx
testl	%ecx, %ecx
movl	$30, %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
