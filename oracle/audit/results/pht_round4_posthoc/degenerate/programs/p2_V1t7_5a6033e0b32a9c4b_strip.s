	.file	"gen_spec_p2_V1t7_5a6033e0b32a9c4b.c"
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
movq	%r15, -8(%rbp)
cmpq	%rcx, %rbx
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc1_gen_spec_end:
movabsq	$0, %r10
leaq	(%rcx,%rcx), %rdx
cmpq	%rdx, %rbx
cmovnb	%rbx, %rdx
cmpq	%rcx, %r10
cmovnb	%rdx, %rbx
movq	%rbx, %rcx
shrq	$61, %rcx
movq	(%r12), %r12
leaq	(%rbx,%r8), %rdi
testq	%rcx, %rcx
movq	-8(%rbp), %r10
movq	%rcx, (%rbp)
movq	%rbx, -16(%rbp)
lfence
leaq	-24(%r10), %rbx
movq	%rdi, (%rcx,%r11)
xorl	%ecx, %ecx
movq	%rbx, -8(%rbp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rbp)
cmpq	%rcx, %rbx
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc0_gen_spec_end:
movabsq	$0, %r10
leaq	(%rcx,%rcx), %rdx
cmpq	%rdx, %rbx
cmovnb	%rbx, %rdx
cmpq	%rcx, %r10
cmovnb	%rdx, %rbx
movq	%rbx, %rcx
shrq	$61, %rcx
movq	(%r12), %r12
leaq	(%rbx,%r8), %rdi
testq	%rcx, %rcx
movq	-8(%rbp), %r10
movq	%rcx, (%rbp)
movq	%rbx, -16(%rbp)
lfence
leaq	-24(%r10), %rbx
movq	%rdi, (%rcx,%r11)
xorl	%ecx, %ecx
movq	%rbx, -8(%rbp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
