	.file	"gen_spec_p2_V1t7_0d771f9b6c633732.c"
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
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movq	%r15, -2056(%rbp)
movq	%r10, %r13
leaq	fn_target, %r13
movl	$18, %r12d
leaq	fn_target, %rdi
movzbl	(%rdi,%r12), %eax
cmpw	$0, -16(%rcx,%rax)
subq	$1, %r12
cmpq	$2, %r12
movl	$23, %r12d
movl	$2, %r13d
movq	-2056(%rbp), %r13
addq	-2072(%rbp), %r12
lfence
leaq	-32(%r12), %r11
movq	%r12, -2072(%rbp)
addq	$10, %r12
leaq	-40(%r13), %rax
shrq	$3, %r12
movq	%r9, -48(%rsp)
shrq	$3, %rax
addq	%r8, -2104(%rbp)
movq	%rax, %rdi
cmpq	%rax, %r12
cmovbe	%r12, %rdi
cmpq	%r8, %rdi
cmpq	$0, -64(%rsp)
cmpq	%rax, %r12
movl	$3, %edi
movl	-2280(%rbp), %r12d
movl	$5, %edi
movl	-2264(%rbp), %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movq	%r15, -2056(%rbp)
movq	%r10, %r13
leaq	fn_target, %r13
movl	$18, %r12d
leaq	fn_target, %rdi
movzbl	(%rdi,%r12), %eax
cmpw	$0, -16(%rcx,%rax)
subq	$1, %r12
cmpq	$2, %r12
movl	$23, %r12d
movl	$2, %r13d
movq	-2056(%rbp), %r13
addq	-2072(%rbp), %r12
lfence
leaq	-32(%r12), %r11
movq	%r12, -2072(%rbp)
addq	$10, %r12
leaq	-40(%r13), %rax
shrq	$3, %r12
movq	%r9, -48(%rsp)
shrq	$3, %rax
addq	%r8, -2104(%rbp)
movq	%rax, %rdi
cmpq	%rax, %r12
cmovbe	%r12, %rdi
cmpq	%r8, %rdi
cmpq	$0, -64(%rsp)
cmpq	%rax, %r12
movl	$3, %edi
movl	-2280(%rbp), %r12d
movl	$5, %edi
movl	-2264(%rbp), %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
