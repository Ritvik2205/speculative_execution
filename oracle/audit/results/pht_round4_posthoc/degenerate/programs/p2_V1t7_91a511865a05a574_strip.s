	.file	"gen_spec_p2_V1t7_91a511865a05a574.c"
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
movzwl	(%r12), %edi
cmpl	%edi, %esi
testl	%r10d, %r13d
cmpl	%r13d, %esi
movslq	%ecx, %rax
addq	$16, %r13
testl	%edx, %r12d
cmpq	%r8, %rdi
movzwl	(%r9), %esi
movl	$16, %ecx
movl	$16, %esi
movl	$0xff, %edi
cmpl	%r12d, %r11d
cmpl	%r8d, %r9d
movslq	%r11d, %r8
addq	$32, %rsi
testl	%r12d, %r11d
cmpq	%rdx, %rsi
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
lfence
movl	%r8d, %edx
movzwl	(%rsi), %r11d
movl	$64, %r10d
movl	$64, %r11d
movl	$32, %r10d
cmpl	%r10d, %r13d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	(%r12), %edi
cmpl	%edi, %esi
testl	%r10d, %r13d
cmpl	%r13d, %esi
movslq	%ecx, %rax
addq	$16, %r13
testl	%edx, %r12d
cmpq	%r8, %rdi
movzwl	(%r9), %esi
movl	$16, %ecx
movl	$16, %esi
movl	$0xff, %edi
cmpl	%r12d, %r11d
cmpl	%r8d, %r9d
movslq	%r11d, %r8
addq	$32, %rsi
testl	%r12d, %r11d
cmpq	%rdx, %rsi
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
lfence
movl	%r8d, %edx
movzwl	(%rsi), %r11d
movl	$64, %r10d
movl	$64, %r11d
movl	$32, %r10d
cmpl	%r10d, %r13d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
