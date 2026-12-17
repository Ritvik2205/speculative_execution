	.file	"gen_spec_p2_V1t7_16f40775254eeffc.c"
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
movl	$8, %ecx
movq	%r15, %rbx
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc1_gen_spec_end:
movq	56(%r15), %r15
movq	%fs:40, %r12
movq	%r12, 8(%rsp)
movq	%rdx, %r12
movq	%rsp, %rdx
cmpl	$8, %eax
movq	$0, (%r12)
lfence
movq	56(%rbx), %r15
movq	%rbp, %rsi
negl	%eax
sbbl	%eax, %eax
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
movq	(%rsp), %rax
movq	%rax, (%r12)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	$8, %ecx
movq	%r15, %rbx
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc0_gen_spec_end:
movq	56(%r15), %r15
movq	%fs:40, %r12
movq	%r12, 8(%rsp)
movq	%rdx, %r12
movq	%rsp, %rdx
cmpl	$8, %eax
movq	$0, (%r12)
lfence
movq	56(%rbx), %r15
movq	%rbp, %rsi
negl	%eax
sbbl	%eax, %eax
movq	8(%rsp), %rdx
subq	%fs:40, %rdx
movq	(%rsp), %rax
movq	%rax, (%r12)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
