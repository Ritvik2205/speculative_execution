	.file	"gen_spec_p2_V1t7_e22bc99408c3aebb.c"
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
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc1_gen_spec_end:
lfence
subq	%rbx, %r13
movabsq	$0, %rdx
subq	%r13, %rcx
addq	%rdi, %r9
mulq	%r12
movq	%r10, %r12
subq	%r12, %rdi
shrq	%r8
addq	%rdx, %r9
shrq	$0, %r11
imulq	$256, %r11, %rax
subq	%r9, %rax
leaq	(%r8,%rcx), %rsi
movl	$1, %r11d
leaq	(%r12), %rcx
addq	%rdi, %rsi
leaq	(%rsi), %r10
subq	$0xff, %r10
cmpq	$8, %r9
cmova	%rdi, %rsi
subq	$32, %rsi
cmpq	$16, %r10
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc0_gen_spec_end:
lfence
subq	%rbx, %r13
movabsq	$0, %rdx
subq	%r13, %rcx
addq	%rdi, %r9
mulq	%r12
movq	%r10, %r12
subq	%r12, %rdi
shrq	%r8
addq	%rdx, %r9
shrq	$0, %r11
imulq	$256, %r11, %rax
subq	%r9, %rax
leaq	(%r8,%rcx), %rsi
movl	$1, %r11d
leaq	(%r12), %rcx
addq	%rdi, %rsi
leaq	(%rsi), %r10
subq	$0xff, %r10
cmpq	$8, %r9
cmova	%rdi, %rsi
subq	$32, %rsi
cmpq	$16, %r10
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
