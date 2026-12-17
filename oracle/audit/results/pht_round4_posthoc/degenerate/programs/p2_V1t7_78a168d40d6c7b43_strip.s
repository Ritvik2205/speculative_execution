	.file	"gen_spec_p2_V1t7_78a168d40d6c7b43.c"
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
movq	-8(%r15), %rbx
movl	$2, %edx
movq	%rcx, %rax
movq	%r10, %r8
cmpl	$2, %ecx
movq	-8(%r15), %rbx
movq	%r10, %r8
movq	$0, -16(%rsp)
testl	%edi, %r8d
movq	-24(%r15), %r10
movq	-8(%r15), %rbx
movl	$2, %edx
movq	%rcx, %rax
movq	%r10, %r8
cmpl	$2, %edi
movq	-8(%r15), %rbx
movq	%r10, %r8
cmpl	$0, -64(%r15)
.Lc1_gen_spec_end:
testl	%r11d, %ebx
xorl	%r9d, %esi
movq	-24(%r15), %r10
movq	-8(%r15), %rbx
movl	$4, %edx
movq	%rcx, %rax
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-8(%r15), %rbx
movl	$2, %edx
movq	%rcx, %rax
movq	%r10, %r8
cmpl	$2, %ecx
movq	-8(%r15), %rbx
movq	%r10, %r8
movq	$0, -16(%rsp)
testl	%edi, %r8d
movq	-24(%r15), %r10
movq	-8(%r15), %rbx
movl	$2, %edx
movq	%rcx, %rax
movq	%r10, %r8
cmpl	$2, %edi
movq	-8(%r15), %rbx
movq	%r10, %r8
cmpl	$0, -64(%r15)
.Lc0_gen_spec_end:
testl	%r11d, %ebx
xorl	%r9d, %esi
movq	-24(%r15), %r10
movq	-8(%r15), %rbx
movl	$4, %edx
movq	%rcx, %rax
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
