	.file	"gen_spec_p2_V1t7_e250b8ed026f44e8.c"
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
testl	%r9d, %r9d
xorl	%r13d, %r13d
movl	$16, %eax
movl	$127, %r10d
movq	%r15, %r9
movl	$0, -8(%r15)
movl	$1, %edi
movl	$17, %r8d
testq	%rax, %r9
orb	$56, -16(%r8)
movl	$0, %r8d
xorl	%eax, %eax
movl	$4, %r10d
movq	%r15, %r9
movl	(%r15), %r8d
testl	%r8d, %r8d
xorl	%eax, %eax
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
movl	$1, %r10d
xorl	%r13d, %r13d
movl	$1, %edi
movl	$0, -8(%r15)
movl	$16, %r8d
lfence
movq	%r15, %r9
movl	(%r15), %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testl	%r9d, %r9d
xorl	%r13d, %r13d
movl	$16, %eax
movl	$127, %r10d
movq	%r15, %r9
movl	$0, -8(%r15)
movl	$1, %edi
movl	$17, %r8d
testq	%rax, %r9
orb	$56, -16(%r8)
movl	$0, %r8d
xorl	%eax, %eax
movl	$4, %r10d
movq	%r15, %r9
movl	(%r15), %r8d
testl	%r8d, %r8d
xorl	%eax, %eax
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
movl	$1, %r10d
xorl	%r13d, %r13d
movl	$1, %edi
movl	$0, -8(%r15)
movl	$16, %r8d
lfence
movq	%r15, %r9
movl	(%r15), %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
