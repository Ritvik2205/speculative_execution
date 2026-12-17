	.file	"gen_spec_p2_V1t7_ff209689e8015cee.c"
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
movq	-24(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
leaq	(%r12), %r10
addq	%r10, %rdx
movl	$8, (%rsi)
xorl	%r13d, %r12d
lfence
addq	$8, %r13
movl	$0, (%rax)
xorl	%r8d, %r11d
movl	$1, (%rsi)
xorl	%r13d, %eax
movl	$0, (%r9)
xorl	%r12d, %r8d
movl	$32, (%rdi)
xorl	%r10d, %r9d
movl	$32, (%r9)
xorl	%r10d, %r9d
movl	$64, (%r11)
xorl	%eax, %r12d
movl	$0xff, (%rdx)
xorl	%esi, %r9d
movq	(%rbx), %rsi
movq	(%rbx), %rdx
addl	$16, %r12d
leaq	(%rcx), %r10
addl	$0xff, %r9d
movq	%r13, (%rcx)
movq	(%r9), %rsi
movq	%r9, %rdi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-24(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
leaq	(%r12), %r10
addq	%r10, %rdx
movl	$8, (%rsi)
xorl	%r13d, %r12d
lfence
addq	$8, %r13
movl	$0, (%rax)
xorl	%r8d, %r11d
movl	$1, (%rsi)
xorl	%r13d, %eax
movl	$0, (%r9)
xorl	%r12d, %r8d
movl	$32, (%rdi)
xorl	%r10d, %r9d
movl	$32, (%r9)
xorl	%r10d, %r9d
movl	$64, (%r11)
xorl	%eax, %r12d
movl	$0xff, (%rdx)
xorl	%esi, %r9d
movq	(%rbx), %rsi
movq	(%rbx), %rdx
addl	$16, %r12d
leaq	(%rcx), %r10
addl	$0xff, %r9d
movq	%r13, (%rcx)
movq	(%r9), %rsi
movq	%r9, %rdi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
