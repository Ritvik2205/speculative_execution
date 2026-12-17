	.file	"gen_spec_p2_V1t7_1df77bf791921a9c.c"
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
movq	%rdx, %r10
movq	%rsi, %r11
subq	$256, %r8
cmpq	(%rbx), %r9
movq	(%rax), %rbx
cmpq	%rbx, %r8
movq	%rax, (%rdi)
addq	$4096, %rax
movq	%rax, %rbx
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc1_gen_spec_end:
lfence
movq	(%rcx), %r10
testq	%r12, %rbx
notq	%r11
movq	%rcx, %rax
andq	%r13, %r10
andq	%rcx, %rbx
movq	%rbx, %rcx
cmpq	%r11, %r13
subq	%rbx, %rsi
movl	$1, %r9d
movq	%r8, %rbx
movl	$1, %r9d
movq	%r13, %r9
movq	%r10, %rcx
movl	$32, %ebx
testq	%rcx, %r8
leaq	(%r13), %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rdx, %r10
movq	%rsi, %r11
subq	$256, %r8
cmpq	(%rbx), %r9
movq	(%rax), %rbx
cmpq	%rbx, %r8
movq	%rax, (%rdi)
addq	$4096, %rax
movq	%rax, %rbx
movq	-16(%r15), %rbx
testq	%rbx, %rbx
.Lc0_gen_spec_end:
lfence
movq	(%rcx), %r10
testq	%r12, %rbx
notq	%r11
movq	%rcx, %rax
andq	%r13, %r10
andq	%rcx, %rbx
movq	%rbx, %rcx
cmpq	%r11, %r13
subq	%rbx, %rsi
movl	$1, %r9d
movq	%r8, %rbx
movl	$1, %r9d
movq	%r13, %r9
movq	%r10, %rcx
movl	$32, %ebx
testq	%rcx, %r8
leaq	(%r13), %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
