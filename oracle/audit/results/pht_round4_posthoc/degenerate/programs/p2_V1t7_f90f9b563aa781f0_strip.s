	.file	"gen_spec_p2_V1t7_f90f9b563aa781f0.c"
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
movq	%rbx, %r9
cmpq	%rcx, %rax
movabsq	$8, %r10
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
leaq	(%rcx,%rcx), %rdi
cmpq	%rbx, %rax
cmovnb	%rax, %rdi
lfence
cmpq	%rcx, %r10
cmovnb	%rax, %rax
movq	%rax, %rcx
shrq	$61, %rcx
movq	(%rdi), %rdi
leaq	(%rax,%rcx), %rbx
testq	%rcx, %rcx
movq	-8(%rbp), %r10
movq	%rcx, (%rbp)
movq	%rax, -16(%rbp)
leaq	-24(%r10), %rax
movq	%r9, (%rcx,%r15)
xorl	%ecx, %ecx
movq	%rax, -8(%rbp)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rbx, %r9
cmpq	%rcx, %rax
movabsq	$8, %r10
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
leaq	(%rcx,%rcx), %rdi
cmpq	%rbx, %rax
cmovnb	%rax, %rdi
lfence
cmpq	%rcx, %r10
cmovnb	%rax, %rax
movq	%rax, %rcx
shrq	$61, %rcx
movq	(%rdi), %rdi
leaq	(%rax,%rcx), %rbx
testq	%rcx, %rcx
movq	-8(%rbp), %r10
movq	%rcx, (%rbp)
movq	%rax, -16(%rbp)
leaq	-24(%r10), %rax
movq	%r9, (%rcx,%r15)
xorl	%ecx, %ecx
movq	%rax, -8(%rbp)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
