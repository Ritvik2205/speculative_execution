	.file	"gen_spec_p2_V1t7_7f14545ba20e84aa.c"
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
movq	%r15, (%rbp)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
cmpq	(%rbp), %rax
movl	-8(%rbp), %esi
cmpl	$31, %r13d
movq	-8(%rsp), %rsi
lfence
movl	-8(%rax), %r12d
testl	%ebx, %r8d
movl	-24(%rbp), %edi
cmpl	$7, %ecx
cmpl	$4096, %esi
movq	-32(%rbp), %rsi
movl	%esi, %r13d
andl	$-8, %edi
movl	$8, -8(%rbp)
andl	$7, %r13d
movl	%esi, -24(%rbp)
shrq	%r13, %r11
movq	%r9, -32(%rbp)
movq	%rax, %rsi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, (%rbp)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
cmpq	(%rbp), %rax
movl	-8(%rbp), %esi
cmpl	$31, %r13d
movq	-8(%rsp), %rsi
lfence
movl	-8(%rax), %r12d
testl	%ebx, %r8d
movl	-24(%rbp), %edi
cmpl	$7, %ecx
cmpl	$4096, %esi
movq	-32(%rbp), %rsi
movl	%esi, %r13d
andl	$-8, %edi
movl	$8, -8(%rbp)
andl	$7, %r13d
movl	%esi, -24(%rbp)
shrq	%r13, %r11
movq	%r9, -32(%rbp)
movq	%rax, %rsi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
