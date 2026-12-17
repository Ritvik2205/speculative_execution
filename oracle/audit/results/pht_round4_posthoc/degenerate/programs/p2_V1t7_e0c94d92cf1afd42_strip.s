	.file	"gen_spec_p2_V1t7_e0c94d92cf1afd42.c"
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
subq	$0xff, %rcx
testq	%r9, %rdx
movq	%r13, %r12
movq	(%r13), %r12
movq	(%r13), %r12
movq	%r8, %r12
testq	%rax, %r13
movq	(%rdx), %r12
movq	%r13, %r9
movq	%r8, %r9
movq	(%rcx), %rdx
movl	$8, %r8d
movq	$16, (%r13)
testq	%r13, %r12
movq	(%r13), %rdx
leaq	(%rsi), %rbx
movq	%r13, %rcx
andq	$0, %rsi
movq	(%r13), %rcx
subq	%rbx, %rdx
movq	%rsi, (%rcx)
cmpl	$256, -8(%r15)
.Lc1_gen_spec_end:
movq	(%r8), %rsi
subq	%r10, %r13
addl	$8, %edi
shrl	$32, %r13d
movq	%r8, (%r10)
movq	$16, (%rbx)
movq	%rsi, (%r12)
lfence
movq	%rdi, %rsi
addq	$4096, %r13
movq	(%r11), %r10
movq	%rax, %r10
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
subq	$0xff, %rcx
testq	%r9, %rdx
movq	%r13, %r12
movq	(%r13), %r12
movq	(%r13), %r12
movq	%r8, %r12
testq	%rax, %r13
movq	(%rdx), %r12
movq	%r13, %r9
movq	%r8, %r9
movq	(%rcx), %rdx
movl	$8, %r8d
movq	$16, (%r13)
testq	%r13, %r12
movq	(%r13), %rdx
leaq	(%rsi), %rbx
movq	%r13, %rcx
andq	$0, %rsi
movq	(%r13), %rcx
subq	%rbx, %rdx
movq	%rsi, (%rcx)
cmpl	$256, -8(%r15)
.Lc0_gen_spec_end:
movq	(%r8), %rsi
subq	%r10, %r13
addl	$8, %edi
shrl	$32, %r13d
movq	%r8, (%r10)
movq	$16, (%rbx)
movq	%rsi, (%r12)
lfence
movq	%rdi, %rsi
addq	$4096, %r13
movq	(%r11), %r10
movq	%rax, %r10
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
