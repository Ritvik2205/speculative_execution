	.file	"gen_spec_p2_V1t7_95282f15ab322ea7.c"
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
movq	%r8, %rax
leaq	fn_target, %rax
movl	$18, %ecx
leaq	fn_target, %rsi
movzbl	(%rsi,%rcx), %edi
cmpw	$0, -16(%r13,%rdi)
subq	$1, %rcx
cmpq	$2, %rcx
movl	$23, %ecx
movl	$2, %r13d
movq	-2072(%rbp), %rax
addq	-2080(%rbp), %rcx
leaq	-40(%rdi), %r8
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
movq	%rcx, -2080(%rbp)
lfence
addq	$10, %rcx
leaq	-48(%rax), %rdi
shrq	$3, %rcx
movq	%r10, -56(%rsp)
shrq	$3, %rdi
addq	%r9, -2056(%rbp)
movq	%rdi, %rsi
cmpq	%rdi, %rcx
cmovbe	%rcx, %rsi
cmpq	%rcx, %rsi
cmpq	$0, -64(%rsp)
cmpq	%rdi, %rcx
movl	$3, %esi
movl	-2272(%rbp), %ecx
movl	$5, %esi
movl	-2296(%rbp), %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movq	%r8, %rax
leaq	fn_target, %rax
movl	$18, %ecx
leaq	fn_target, %rsi
movzbl	(%rsi,%rcx), %edi
cmpw	$0, -16(%r13,%rdi)
subq	$1, %rcx
cmpq	$2, %rcx
movl	$23, %ecx
movl	$2, %r13d
movq	-2072(%rbp), %rax
addq	-2080(%rbp), %rcx
leaq	-40(%rdi), %r8
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
movq	%rcx, -2080(%rbp)
lfence
addq	$10, %rcx
leaq	-48(%rax), %rdi
shrq	$3, %rcx
movq	%r10, -56(%rsp)
shrq	$3, %rdi
addq	%r9, -2056(%rbp)
movq	%rdi, %rsi
cmpq	%rdi, %rcx
cmovbe	%rcx, %rsi
cmpq	%rcx, %rsi
cmpq	$0, -64(%rsp)
cmpq	%rdi, %rcx
movl	$3, %esi
movl	-2272(%rbp), %ecx
movl	$5, %esi
movl	-2296(%rbp), %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
