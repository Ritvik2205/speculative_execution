	.file	"gen_spec_p2_V1t7_a0091f240cfab115.c"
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
movzwl	%cx, %ecx
subq	%rax, %rdx
movabsq	$4223091239536077, %rax
imulq	%rdx, %r9
subq	%rdx, %rcx
addq	%rdi, %rcx
mulq	%r9
movq	%r9, %rax
subq	%rdx, %rax
shrq	%rax
addq	%rax, %rdx
shrq	$15, %rdx
imulq	$65521, %rdx, %rdx
subq	%rdx, %r9
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
leaq	(%rcx,%r9), %rdx
movl	$65520, %ecx
leaq	65521(%rdx), %rax
addq	%rsi, %r8
lfence
leaq	-1(%r8), %rcx
subq	$65522, %r8
cmpq	$65520, %rcx
cmova	%r8, %rcx
subq	$65521, %rdx
cmpq	$131041, %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	%cx, %ecx
subq	%rax, %rdx
movabsq	$4223091239536077, %rax
imulq	%rdx, %r9
subq	%rdx, %rcx
addq	%rdi, %rcx
mulq	%r9
movq	%r9, %rax
subq	%rdx, %rax
shrq	%rax
addq	%rax, %rdx
shrq	$15, %rdx
imulq	$65521, %rdx, %rdx
subq	%rdx, %r9
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
leaq	(%rcx,%r9), %rdx
movl	$65520, %ecx
leaq	65521(%rdx), %rax
addq	%rsi, %r8
lfence
leaq	-1(%r8), %rcx
subq	$65522, %r8
cmpq	$65520, %rcx
cmova	%r8, %rcx
subq	$65521, %rdx
cmpq	$131041, %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
