	.file	"gen_spec_p2_V1t7_56e3645a15dbb437.c"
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
addq	%r13, %rax
cmpl	$15, %edi
movl	$1, %r13d
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
movl	$4, %eax
salq	%rdi, %r13
testl	$0xff, %r13d
movl	$-34, %eax
testl	$64, %r13d
lfence
leaq	-2056(%rbp), %r13
movslq	(%r13,%rdi), %rax
addq	%r13, %rax
movl	$1, (%r15)
xorl	%eax, %eax
movl	$32, (%r15)
xorl	%eax, %eax
movl	$0, (%r15)
xorl	%eax, %eax
movl	$2, (%r15)
xorl	%eax, %eax
movl	$32, (%r15)
xorl	%eax, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
addq	%r13, %rax
cmpl	$15, %edi
movl	$1, %r13d
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
movl	$4, %eax
salq	%rdi, %r13
testl	$0xff, %r13d
movl	$-34, %eax
testl	$64, %r13d
lfence
leaq	-2056(%rbp), %r13
movslq	(%r13,%rdi), %rax
addq	%r13, %rax
movl	$1, (%r15)
xorl	%eax, %eax
movl	$32, (%r15)
xorl	%eax, %eax
movl	$0, (%r15)
xorl	%eax, %eax
movl	$2, (%r15)
xorl	%eax, %eax
movl	$32, (%r15)
xorl	%eax, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
