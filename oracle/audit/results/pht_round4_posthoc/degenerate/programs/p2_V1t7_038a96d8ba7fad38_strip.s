	.file	"gen_spec_p2_V1t7_038a96d8ba7fad38.c"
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
testl	$0xff, %esi
leaq	-2064(%rbp), %rsi
movslq	(%rsi,%r13), %r9
movzbl	(%r15), %ebx
movl	%ebx, %r9d
cmpl	$15, %r9d
.Lc1_gen_spec_end:
lfence
addq	%rsi, %r9
movl	$1, (%rax)
xorl	%r9d, %r9d
movl	$1, (%rax)
xorl	%r9d, %r9d
movl	$0, (%rax)
xorl	%r9d, %r9d
movl	$2, (%rax)
xorl	%r9d, %r9d
movl	$8, (%rax)
xorl	%r9d, %r9d
movl	$7, (%rax)
xorl	%r9d, %r9d
movl	$64, (%rax)
xorl	%r9d, %r9d
movl	$1, (%rax)
xorl	%r9d, %r9d
movq	-2072(%rbp), %r9
movq	(%r9), %rcx
addl	$1, %r9d
leaq	-2056(%rbp), %rcx
addl	$1, %r9d
movq	%rax, -32(%rsp)
movq	-32(%rsp), %rax
movq	%r9, %rcx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
testl	$0xff, %esi
leaq	-2064(%rbp), %rsi
movslq	(%rsi,%r13), %r9
movzbl	(%r15), %ebx
movl	%ebx, %r9d
cmpl	$15, %r9d
.Lc0_gen_spec_end:
lfence
addq	%rsi, %r9
movl	$1, (%rax)
xorl	%r9d, %r9d
movl	$1, (%rax)
xorl	%r9d, %r9d
movl	$0, (%rax)
xorl	%r9d, %r9d
movl	$2, (%rax)
xorl	%r9d, %r9d
movl	$8, (%rax)
xorl	%r9d, %r9d
movl	$7, (%rax)
xorl	%r9d, %r9d
movl	$64, (%rax)
xorl	%r9d, %r9d
movl	$1, (%rax)
xorl	%r9d, %r9d
movq	-2072(%rbp), %r9
movq	(%r9), %rcx
addl	$1, %r9d
leaq	-2056(%rbp), %rcx
addl	$1, %r9d
movq	%rax, -32(%rsp)
movq	-32(%rsp), %rax
movq	%r9, %rcx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
