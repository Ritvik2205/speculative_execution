	.file	"gen_spec_p2_V1t7_aa2de0ff95f6fe45.c"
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
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc1_gen_spec_end:
movq	%r12, %r8
cmpq	-8(%r15), %r12
movq	-16(%r15), %r15
cmpq	%r12, %r15
movq	%r8, -16(%rbp)
movq	%r8, %rsi
movq	-2072(%rbp), %rsi
testq	%rsi, %rsi
notq	%rsi
lfence
movq	%r8, %r12
andq	%rsi, %r15
andq	%rsi, %r12
movq	%r15, %r10
cmpq	%r12, %r15
subq	%r15, %r12
movl	$4, %eax
movq	%r12, %rcx
movl	$8, %eax
movq	%rcx, %r12
movq	%r10, %r15
testq	%rsi, %rsi
leaq	-32(%rsi), %rax
negq	%rsi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc0_gen_spec_end:
movq	%r12, %r8
cmpq	-8(%r15), %r12
movq	-16(%r15), %r15
cmpq	%r12, %r15
movq	%r8, -16(%rbp)
movq	%r8, %rsi
movq	-2072(%rbp), %rsi
testq	%rsi, %rsi
notq	%rsi
lfence
movq	%r8, %r12
andq	%rsi, %r15
andq	%rsi, %r12
movq	%r15, %r10
cmpq	%r12, %r15
subq	%r15, %r12
movl	$4, %eax
movq	%r12, %rcx
movl	$8, %eax
movq	%rcx, %r12
movq	%r10, %r15
testq	%rsi, %rsi
leaq	-32(%rsi), %rax
negq	%rsi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
