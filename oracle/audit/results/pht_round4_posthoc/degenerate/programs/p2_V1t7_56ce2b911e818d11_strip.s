	.file	"gen_spec_p2_V1t7_56ce2b911e818d11.c"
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
movq	%r15, -2056(%rbp)
movb	$1, -2064(%rbp)
movl	-2072(%rbp), %r8d
movb	$0, -2080(%rbp)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
lfence
movl	%r12d, -2096(%rbp)
leaq	fn_target, %r12
movb	%sil, (%r12,%rcx)
movl	%r8d, %ecx
cmpl	$2, %r9d
testl	$4095, %edi
movl	%edi, %r12d
xorl	%r9d, %r9d
leaq	fn_target, %r13
salq	$3, %r12
leaq	fn_target, %rsi
movslq	(%r13,%r9), %rcx
movzwl	(%r13,%r9), %esi
addq	$4, %r9
addq	$5, %rcx
imulq	%rsi, %rcx
addq	%rcx, %r12
cmpq	$0xff, %r9
shrl	%edi
movl	%r8d, %ecx
cmpl	%edi, %r8d
movl	-2056(%rbp), %r9d
subq	-2104(%rbp), %r9
shrq	$3, %r12
shrq	%r9
cmpq	%r9, %r12
cmpl	$32768, %ecx
movzbl	%cl, %ecx
cmpl	$2, %r9d
cmpl	$0, %edi
movl	$1, %ecx
leaq	fn_target, %r12
movslq	%esi, %rsi
movzbl	(%r12,%rsi), %esi
leaq	fn_target, %r12
addw	$1, -200(%r12,%rsi)
cmpl	$255, %r9d
movl	%r9d, %r12d
leaq	fn_target, %rsi
sarl	$7, %r12d
addl	$256, %r12d
movslq	%r12d, %r12
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movb	$1, -2064(%rbp)
movl	-2072(%rbp), %r8d
movb	$0, -2080(%rbp)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
lfence
movl	%r12d, -2096(%rbp)
leaq	fn_target, %r12
movb	%sil, (%r12,%rcx)
movl	%r8d, %ecx
cmpl	$2, %r9d
testl	$4095, %edi
movl	%edi, %r12d
xorl	%r9d, %r9d
leaq	fn_target, %r13
salq	$3, %r12
leaq	fn_target, %rsi
movslq	(%r13,%r9), %rcx
movzwl	(%r13,%r9), %esi
addq	$4, %r9
addq	$5, %rcx
imulq	%rsi, %rcx
addq	%rcx, %r12
cmpq	$0xff, %r9
shrl	%edi
movl	%r8d, %ecx
cmpl	%edi, %r8d
movl	-2056(%rbp), %r9d
subq	-2104(%rbp), %r9
shrq	$3, %r12
shrq	%r9
cmpq	%r9, %r12
cmpl	$32768, %ecx
movzbl	%cl, %ecx
cmpl	$2, %r9d
cmpl	$0, %edi
movl	$1, %ecx
leaq	fn_target, %r12
movslq	%esi, %rsi
movzbl	(%r12,%rsi), %esi
leaq	fn_target, %r12
addw	$1, -200(%r12,%rsi)
cmpl	$255, %r9d
movl	%r9d, %r12d
leaq	fn_target, %rsi
sarl	$7, %r12d
addl	$256, %r12d
movslq	%r12d, %r12
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
