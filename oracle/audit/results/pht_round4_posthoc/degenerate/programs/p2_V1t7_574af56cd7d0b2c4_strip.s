	.file	"gen_spec_p2_V1t7_574af56cd7d0b2c4.c"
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
movq	%r15, -8(%rsp)
movq	%rbp, -16(%rsp)
testq	%rdi, %rdi
movq	-2072(%rbp), %rax
leaq	-32(%rbp), %rsi
movq	%rdi, %r11
cmpq	%rcx, %rax
subq	%rax, %rcx
movq	%r9, %r11
leaq	(%rdi,%rcx), %rsi
testl	%ecx, %ecx
movq	-32(%rsi), %rdi
addq	$8, %rsi
testq	%rdi, %rdi
leaq	fn_target, %rax
xorl	%esi, %esi
movq	%r9, %r11
movq	%rcx, %rbx
movq	%rcx, %r11
movq	%rcx, -40(%rsp)
movq	%r8, (%rbp,%rsi)
movq	-32(%rsp), %rsi
movq	%rsi, %r11
movq	%rcx, -48(%rsp)
cmpl	$32, %ecx
leaq	-8(%rsp), %r9
leaq	-56(%rcx), %rdi
movl	$33, %r10d
movq	%rsi, %rdi
movq	%r9, %r11
movq	%r9, %r11
movq	%r9, %r11
movl	%ecx, %esi
movq	(%rax), %rdi
movq	%rdi, %r11
cmpl	%ecx, %esi
movl	%esi, %r8d
subl	%ecx, %r8d
subl	$1, %r8d
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movslq	%r9d, %rdi
cmpb	$47, -8(%rsp,%rdi)
lfence
movslq	%ecx, %r8
movq	%rbp, %r11
movq	%rdi, %r9
subq	%r9, %r11
addq	%r9, %r11
testl	%ecx, %ecx
movq	-32(%rax), %rcx
addq	$8, %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movq	%rbp, -16(%rsp)
testq	%rdi, %rdi
movq	-2072(%rbp), %rax
leaq	-32(%rbp), %rsi
movq	%rdi, %r11
cmpq	%rcx, %rax
subq	%rax, %rcx
movq	%r9, %r11
leaq	(%rdi,%rcx), %rsi
testl	%ecx, %ecx
movq	-32(%rsi), %rdi
addq	$8, %rsi
testq	%rdi, %rdi
leaq	fn_target, %rax
xorl	%esi, %esi
movq	%r9, %r11
movq	%rcx, %rbx
movq	%rcx, %r11
movq	%rcx, -40(%rsp)
movq	%r8, (%rbp,%rsi)
movq	-32(%rsp), %rsi
movq	%rsi, %r11
movq	%rcx, -48(%rsp)
cmpl	$32, %ecx
leaq	-8(%rsp), %r9
leaq	-56(%rcx), %rdi
movl	$33, %r10d
movq	%rsi, %rdi
movq	%r9, %r11
movq	%r9, %r11
movq	%r9, %r11
movl	%ecx, %esi
movq	(%rax), %rdi
movq	%rdi, %r11
cmpl	%ecx, %esi
movl	%esi, %r8d
subl	%ecx, %r8d
subl	$1, %r8d
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movslq	%r9d, %rdi
cmpb	$47, -8(%rsp,%rdi)
lfence
movslq	%ecx, %r8
movq	%rbp, %r11
movq	%rdi, %r9
subq	%r9, %r11
addq	%r9, %r11
testl	%ecx, %ecx
movq	-32(%rax), %rcx
addq	$8, %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
