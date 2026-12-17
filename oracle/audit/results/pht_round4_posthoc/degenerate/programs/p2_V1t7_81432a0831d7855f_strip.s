	.file	"gen_spec_p2_V1t7_81432a0831d7855f.c"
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
movq %r15, sljit_page_align.-2048(%rbp)
movq	%rsi, %rbx
cmpq	8(%rdi), %rsi
movq	16(%rdi), %rdi
cmpq	%rsi, %rdi
movq	%rbx, 16(%rbp)
movq	%rbx, %rax
movq	sljit_page_align.-2048(%rbp), %rax
testq	%rax, %rax
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
notq	%rax
lfence
movq	%rbx, %rsi
andq	%rax, %rdi
andq	%rax, %rsi
movq	%rdi, %r12
cmpq	%rsi, %rdi
subq	%rdi, %rsi
movl	$4, %edx
movq	%rsi, %r13
movl	$8, %edx
movq	%r13, %rsi
movq	%r12, %rdi
movl	$30, %edi
testq	%rax, %rax
leaq	-1(%rax), %rdx
negq	%rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, sljit_page_align.-2048(%rbp)
movq	%rsi, %rbx
cmpq	8(%rdi), %rsi
movq	16(%rdi), %rdi
cmpq	%rsi, %rdi
movq	%rbx, 16(%rbp)
movq	%rbx, %rax
movq	sljit_page_align.-2048(%rbp), %rax
testq	%rax, %rax
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
notq	%rax
lfence
movq	%rbx, %rsi
andq	%rax, %rdi
andq	%rax, %rsi
movq	%rdi, %r12
cmpq	%rsi, %rdi
subq	%rdi, %rsi
movl	$4, %edx
movq	%rsi, %r13
movl	$8, %edx
movq	%r13, %rsi
movq	%r12, %rdi
movl	$30, %edi
testq	%rax, %rax
leaq	-1(%rax), %rdx
negq	%rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
