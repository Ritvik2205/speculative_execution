	.file	"gen_spec_p2_V1t7_4eb17911e5f558bf.c"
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
movq	%rdx, %r11
movq	%r12, %r13
xorl	%r12d, %eax
xorl	%edx, %r10d
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc1_gen_spec_end:
cmpq	$32, %r8
movq	%rcx, %r11
testl	%r10d, %eax
movl	(%r13), %edx
lfence
addq	$4096, %r10
cmpl	%edx, %edi
addl	$0, %r10d
cmpl	%edi, %esi
movq	(%r8), %rcx
leaq	(%rax,%rsi), %r13
leaq	(%rsi,%rdx), %r11
movq	(%rsi,%rax), %rbx
cmpq	$8, %r8
addq	$32, %r13
xorl	%eax, %edx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rdx, %r11
movq	%r12, %r13
xorl	%r12d, %eax
xorl	%edx, %r10d
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc0_gen_spec_end:
cmpq	$32, %r8
movq	%rcx, %r11
testl	%r10d, %eax
movl	(%r13), %edx
lfence
addq	$4096, %r10
cmpl	%edx, %edi
addl	$0, %r10d
cmpl	%edi, %esi
movq	(%r8), %rcx
leaq	(%rax,%rsi), %r13
leaq	(%rsi,%rdx), %r11
movq	(%rsi,%rax), %rbx
cmpq	$8, %r8
addq	$32, %r13
xorl	%eax, %edx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
