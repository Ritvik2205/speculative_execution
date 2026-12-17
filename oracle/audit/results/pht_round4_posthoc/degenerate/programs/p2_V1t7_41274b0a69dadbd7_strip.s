	.file	"gen_spec_p2_V1t7_41274b0a69dadbd7.c"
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
xorl	%ebx, %ebx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
addq	$1, %rbx
movb	%al, (%r10,%rbx)
cmpl	$10, %eax
cmpq	$8, %rbx
movq	%r9, %r8
cmpl	$-1, %eax
movl	-2064(%rbp), %eax
lfence
testq	%rbx, %rbx
movzbl	-8(%rsp), %r11d
testl	%eax, %eax
cmpb	$10, %r11b
cmpq	%r9, -2072(%rbp)
movq	%r9, %r8
movl	$1, %eax
movq	-32(%rsp), %r11
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
xorl	%ebx, %ebx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
addq	$1, %rbx
movb	%al, (%r10,%rbx)
cmpl	$10, %eax
cmpq	$8, %rbx
movq	%r9, %r8
cmpl	$-1, %eax
movl	-2064(%rbp), %eax
lfence
testq	%rbx, %rbx
movzbl	-8(%rsp), %r11d
testl	%eax, %eax
cmpb	$10, %r11b
cmpq	%r9, -2072(%rbp)
movq	%r9, %r8
movl	$1, %eax
movq	-32(%rsp), %r11
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
