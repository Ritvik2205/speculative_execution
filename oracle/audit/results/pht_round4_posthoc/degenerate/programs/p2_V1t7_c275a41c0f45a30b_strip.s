	.file	"gen_spec_p2_V1t7_c275a41c0f45a30b.c"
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
cmpq	$1, %rdi
leaq	(%rsi), %rdx
movzwl	(%rdi), %edx
testl	%edx, %esi
movslq	%edx, %r13
movw	%r10w, (%rsi)
addq	$64, %rdi
cmpq	%r8, %rax
leaq	(%r10), %r13
xorl	%eax, %r11d
movl	-8(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
leaq	(%r8), %r13
movl	$1, %esi
lfence
movl	%r13d, %edx
movl	$32, %esi
addq	$1, %rbx
cmpq	$32, %r8
movq	(%r12), %r10
addq	$64, %rcx
movq	(%r9), %rsi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpq	$1, %rdi
leaq	(%rsi), %rdx
movzwl	(%rdi), %edx
testl	%edx, %esi
movslq	%edx, %r13
movw	%r10w, (%rsi)
addq	$64, %rdi
cmpq	%r8, %rax
leaq	(%r10), %r13
xorl	%eax, %r11d
movl	-8(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
leaq	(%r8), %r13
movl	$1, %esi
lfence
movl	%r13d, %edx
movl	$32, %esi
addq	$1, %rbx
cmpq	$32, %r8
movq	(%r12), %r10
addq	$64, %rcx
movq	(%r9), %rsi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
