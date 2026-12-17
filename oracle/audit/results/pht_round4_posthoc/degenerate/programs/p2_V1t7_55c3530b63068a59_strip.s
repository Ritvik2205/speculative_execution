	.file	"gen_spec_p2_V1t7_55c3530b63068a59.c"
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
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
movl	(%rcx), %eax
movl	%r10d, %r12d
testl	%r13d, %r12d
lfence
movl	(%r13), %r10d
testl	%r9d, %r11d
cmpl	$16, %esi
movq	(%rcx), %rax
movl	%r12d, %r8d
movzbl	(%rdi,%rsi), %r10d
xorl	%eax, %ebx
cmpl	$0, %edx
cmpl	$8, %r12d
movl	$1, %eax
cmpl	$8, %r9d
movq	(%r11), %rdx
movl	(%rbx), %edi
addl	%eax, %edx
movl	%r9d, %r12d
xorl	%eax, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
movl	(%rcx), %eax
movl	%r10d, %r12d
testl	%r13d, %r12d
lfence
movl	(%r13), %r10d
testl	%r9d, %r11d
cmpl	$16, %esi
movq	(%rcx), %rax
movl	%r12d, %r8d
movzbl	(%rdi,%rsi), %r10d
xorl	%eax, %ebx
cmpl	$0, %edx
cmpl	$8, %r12d
movl	$1, %eax
cmpl	$8, %r9d
movq	(%r11), %rdx
movl	(%rbx), %edi
addl	%eax, %edx
movl	%r9d, %r12d
xorl	%eax, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
