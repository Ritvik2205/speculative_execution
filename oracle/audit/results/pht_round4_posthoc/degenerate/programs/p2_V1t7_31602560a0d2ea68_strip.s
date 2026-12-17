	.file	"gen_spec_p2_V1t7_31602560a0d2ea68.c"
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
movq	%rbx, %rdx
movl	%r12d, %eax
movq	%r12, %rcx
movl	%r10d, %edx
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
movq	%rax, %r9
movl	%r13d, %r11d
subq	$16, %r13
cmpl	%r13d, %ebx
movq	%r9, %r11
cmpq	%rdi, %r8
xorl	%ebx, %r13d
cmpl	$0, %edx
movl	$256, %r9d
movq	%rsi, %rdi
testl	%edx, %eax
xorl	%r9d, %edi
xorl	%r10d, %edi
xorl	%ebx, %ecx
movl	$4096, %r11d
movl	$8, %edx
movq	%r13, %rdi
testq	%r8, %rcx
xorl	%edx, %edi
movq	%rdx, %r10
movl	%r12d, %edi
movb	$4096, (%r8)
movl	$64, %ebx
movl	$8, %edi
lfence
movq	%r10, %r9
testq	%rdx, %r13
movb	$0xff, (%r12)
addq	$0xff, %r8
xorl	%esi, %r8d
movl	%r9d, %esi
movq	%rbx, %r10
xorl	%ecx, %r8d
testl	%edx, %ecx
xorl	%edi, %r10d
xorl	%edx, %ebx
movl	%r12d, %r8d
movl	$8, %r9d
movq	%r10, %r9
testq	%r11, %r12
movb	$256, (%r12)
movl	(%r8), %r11d
addq	$4096, %r9
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rbx, %rdx
movl	%r12d, %eax
movq	%r12, %rcx
movl	%r10d, %edx
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
movq	%rax, %r9
movl	%r13d, %r11d
subq	$16, %r13
cmpl	%r13d, %ebx
movq	%r9, %r11
cmpq	%rdi, %r8
xorl	%ebx, %r13d
cmpl	$0, %edx
movl	$256, %r9d
movq	%rsi, %rdi
testl	%edx, %eax
xorl	%r9d, %edi
xorl	%r10d, %edi
xorl	%ebx, %ecx
movl	$4096, %r11d
movl	$8, %edx
movq	%r13, %rdi
testq	%r8, %rcx
xorl	%edx, %edi
movq	%rdx, %r10
movl	%r12d, %edi
movb	$4096, (%r8)
movl	$64, %ebx
movl	$8, %edi
lfence
movq	%r10, %r9
testq	%rdx, %r13
movb	$0xff, (%r12)
addq	$0xff, %r8
xorl	%esi, %r8d
movl	%r9d, %esi
movq	%rbx, %r10
xorl	%ecx, %r8d
testl	%edx, %ecx
xorl	%edi, %r10d
xorl	%edx, %ebx
movl	%r12d, %r8d
movl	$8, %r9d
movq	%r10, %r9
testq	%r11, %r12
movb	$256, (%r12)
movl	(%r8), %r11d
addq	$4096, %r9
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
