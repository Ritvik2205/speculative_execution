	.file	"gen_spec_p2_V1t7_0c30bf421d080b3f.c"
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
movq %r15, 8(%rsp)
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
lfence
movq	16(%rsp), %rax
movzwl	142(%rax), %eax
subl	$1, %eax
imull	%rcx, %eax
cltq
addq	%r13, %rax
movq	%rax, 16(%rsp)
cmpq	%rbx, %r13
movzwl	24(%rsp), %rdx
movq	%rbx, %r12
movq	%rdx, %rax
negq	%rax
movq	%rax, 24(%rsp)
movl	$2, %eax
subq	%rdx, %rax
movq	24(%rsp), %rax
addq	%rax, %r12
cmpq	%r12, %r13
movq	8(%rsp), %rdi
leaq	(%r12,%rbp), %rsi
testl	%eax, %eax
movq	16(%rsp), %rax
cmpq	%rax, %rbx
movq	%rbx, %r13
movq	16(%rsp), %rax
addq	%rdx, %r13
cmpq	%rax, %r13
movq	8(%rsp), %rdi
leaq	0(%r13,%rbp), %rsi
testl	%eax, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 8(%rsp)
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
lfence
movq	16(%rsp), %rax
movzwl	142(%rax), %eax
subl	$1, %eax
imull	%rcx, %eax
cltq
addq	%r13, %rax
movq	%rax, 16(%rsp)
cmpq	%rbx, %r13
movzwl	24(%rsp), %rdx
movq	%rbx, %r12
movq	%rdx, %rax
negq	%rax
movq	%rax, 24(%rsp)
movl	$2, %eax
subq	%rdx, %rax
movq	24(%rsp), %rax
addq	%rax, %r12
cmpq	%r12, %r13
movq	8(%rsp), %rdi
leaq	(%r12,%rbp), %rsi
testl	%eax, %eax
movq	16(%rsp), %rax
cmpq	%rax, %rbx
movq	%rbx, %r13
movq	16(%rsp), %rax
addq	%rdx, %r13
cmpq	%rax, %r13
movq	8(%rsp), %rdi
leaq	0(%r13,%rbp), %rsi
testl	%eax, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
