	.file	"gen_spec_p2_V1t7_93bd41c82a8be789.c"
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
movq	%rcx, %rdi
subq	$256, %rbx
movq	(%rdi), %r9
movq	(%rcx), %rdi
movq	(%rsi), %r12
cmpq	%rcx, %r9
cmovbe	%rax, %r13
xorl	%ebx, %edx
movl	-24(%r15), %r8d
testl	%r8d, %r8d
.Lc1_gen_spec_end:
leaq	(%r8), %r9
testq	%rbx, %rcx
testq	%r12, %r11
testq	%rdx, %r11
movq	(%rbx), %rsi
cmpq	%rdi, %r10
movb	$32, (%r13,%r11)
movl	%ebx, %edx
addq	$64, %r11
movb	$4096, (%rdx)
lfence
movq	%r10, %rax
movq	(%r9), %rbx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rcx, %rdi
subq	$256, %rbx
movq	(%rdi), %r9
movq	(%rcx), %rdi
movq	(%rsi), %r12
cmpq	%rcx, %r9
cmovbe	%rax, %r13
xorl	%ebx, %edx
movl	-24(%r15), %r8d
testl	%r8d, %r8d
.Lc0_gen_spec_end:
leaq	(%r8), %r9
testq	%rbx, %rcx
testq	%r12, %r11
testq	%rdx, %r11
movq	(%rbx), %rsi
cmpq	%rdi, %r10
movb	$32, (%r13,%r11)
movl	%ebx, %edx
addq	$64, %r11
movb	$4096, (%rdx)
lfence
movq	%r10, %rax
movq	(%r9), %rbx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
