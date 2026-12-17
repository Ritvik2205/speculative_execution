	.file	"gen_spec_p2_V1t7_b0fdda35c553fc69.c"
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
movq %r15, 8(%rbp)
testl	%edx, %edx
movslq	8(%rdi), %rdi
movl	$2147483646, %eax
movl	%edx, %ebx
subl	%edi, %eax
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc1_gen_spec_end:
cmpl	%edx, %eax
movq	%rsi, %r12
leal	1(%rdi,%rdx), %esi
cmpl	%esi, 12(%rbp)
movq	%rbp, %rdi
cmpl	$-1, %eax
movslq	8(%rbp), %rdi
movslq	%ebx, %rdx
addq	0(%rbp), %rdi
lfence
movq	%r12, %rsi
movl	8(%rbp), %eax
movq	0(%rbp), %rdx
addl	%ebx, %eax
movl	%eax, 8(%rbp)
cltq
movb	$0, (%rdx,%rax)
movl	%ebx, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 8(%rbp)
testl	%edx, %edx
movslq	8(%rdi), %rdi
movl	$2147483646, %eax
movl	%edx, %ebx
subl	%edi, %eax
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc0_gen_spec_end:
cmpl	%edx, %eax
movq	%rsi, %r12
leal	1(%rdi,%rdx), %esi
cmpl	%esi, 12(%rbp)
movq	%rbp, %rdi
cmpl	$-1, %eax
movslq	8(%rbp), %rdi
movslq	%ebx, %rdx
addq	0(%rbp), %rdi
lfence
movq	%r12, %rsi
movl	8(%rbp), %eax
movq	0(%rbp), %rdx
addl	%ebx, %eax
movl	%eax, 8(%rbp)
cltq
movb	$0, (%rdx,%rax)
movl	%ebx, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
