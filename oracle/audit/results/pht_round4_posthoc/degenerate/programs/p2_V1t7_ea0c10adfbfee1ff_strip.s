	.file	"gen_spec_p2_V1t7_ea0c10adfbfee1ff.c"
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
xorl	%esi, %r11d
movabsq	$8, %rcx
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc1_gen_spec_end:
movq	%r11, %r9
lfence
subq	%rsi, %rcx
cmpq	%r13, (%rax)
movq	%rdx, (%r8)
movl	$4096, %r13d
cmpl	$1, %r12d
movq	(%rax), %r9
testq	%rsi, %r8
movq	%r11, %rdx
addq	%rdi, %r9
addq	%rcx, %r13
movq	%rbx, (%rsi)
movq	%rdi, %r10
cmpq	%r9, %rcx
addq	%r12, %rdi
movl	$8, (%r8)
movq	%r8, (%rdi)
xorl	%r11d, %ebx
movq	$1, (%r10)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
xorl	%esi, %r11d
movabsq	$8, %rcx
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc0_gen_spec_end:
movq	%r11, %r9
lfence
subq	%rsi, %rcx
cmpq	%r13, (%rax)
movq	%rdx, (%r8)
movl	$4096, %r13d
cmpl	$1, %r12d
movq	(%rax), %r9
testq	%rsi, %r8
movq	%r11, %rdx
addq	%rdi, %r9
addq	%rcx, %r13
movq	%rbx, (%rsi)
movq	%rdi, %r10
cmpq	%r9, %rcx
addq	%r12, %rdi
movl	$8, (%r8)
movq	%r8, (%rdi)
xorl	%r11d, %ebx
movq	$1, (%r10)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
