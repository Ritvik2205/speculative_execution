	.file	"gen_spec_p2_V1t7_42e463850da0e938.c"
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
movq	%r12, (%r13)
testq	%rbx, %r12
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
movq	%r13, %rax
lfence
movq	%r12, (%r10)
movq	(%r12), %rbx
movl	%r11d, %r10d
movl	%eax, (%rsi)
movb	%r11b, (%r12)
shrq	$8, %rsi
movzbl	%bl, %ecx
movq	%rcx, (%rbx)
movq	%rcx, (%r11)
xorl	%edx, %esi
testq	%r9, %r12
movq	(%rsi), %r9
testq	%rdx, %rax
movl	(%r10), %r11d
cmpl	$256, %ecx
cmpl	$8, (%r13)
movq	%r12, (%r9)
movq	%rbx, %rsi
movq	(%rdx), %rbx
movq	%rcx, %r9
testq	%r12, %r9
movq	$8, (%rsi)
movl	(%r11), %edx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r12, (%r13)
testq	%rbx, %r12
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
movq	%r13, %rax
lfence
movq	%r12, (%r10)
movq	(%r12), %rbx
movl	%r11d, %r10d
movl	%eax, (%rsi)
movb	%r11b, (%r12)
shrq	$8, %rsi
movzbl	%bl, %ecx
movq	%rcx, (%rbx)
movq	%rcx, (%r11)
xorl	%edx, %esi
testq	%r9, %r12
movq	(%rsi), %r9
testq	%rdx, %rax
movl	(%r10), %r11d
cmpl	$256, %ecx
cmpl	$8, (%r13)
movq	%r12, (%r9)
movq	%rbx, %rsi
movq	(%rdx), %rbx
movq	%rcx, %r9
testq	%r12, %r9
movq	$8, (%rsi)
movl	(%r11), %edx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
