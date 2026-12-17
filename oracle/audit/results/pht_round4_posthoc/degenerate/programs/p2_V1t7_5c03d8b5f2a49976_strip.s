	.file	"gen_spec_p2_V1t7_5c03d8b5f2a49976.c"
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
movq	-8(%r13), %r11
movq	(%r13), %r9
addq	$12, %rbx
cmpq	%r11, %r9
subq	%r9, %r11
leaq	(%rbx,%r11), %rbx
addq	$16, %r13
cmpq	%r8, %r13
movq	%r12, %r8
testq	%r13, %r13
addl	$1, %r10d
leaq	-16(%r13), %r9
movslq	%ebx, %rax
movq	%r9, (%rcx)
salq	$3, %rcx
movq	%r9, -24(%rsp)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
leaq	(%r9,%r8), %rdi
testq	%r15, %r15
movq	%rdi, (%r15)
leaq	-32(%r9,%rcx), %rbx
lfence
testl	%esi, %eax
subl	$1, %esi
shrl	%eax
movl	%r10d, %r8d
movq	-24(%rsp), %r12
leaq	-40(%r13,%r8), %r13
movq	%r8, -16(%rsp)
movq	%r13, -8(%rsp)
movq	-40(%r12), %r11
subq	%r13, %r15
leaq	(%r15,%r11), %r12
leaq	(%r11,%r13), %r8
movq	%rax, %r11
movq	%r13, %rbx
leaq	(%r13,%r8), %r13
addq	$8, %r10
movq	%rbx, -32(%r10)
testq	%rax, %r12
movq	%r15, (%r10)
addq	$8, %r8
movl	$0, (%r13)
leaq	-48(%r13), %rbx
cmpq	%rbx, -8(%rsp)
movq	(%rbp), %r15
movq	-32(%rbp), %r13
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-8(%r13), %r11
movq	(%r13), %r9
addq	$12, %rbx
cmpq	%r11, %r9
subq	%r9, %r11
leaq	(%rbx,%r11), %rbx
addq	$16, %r13
cmpq	%r8, %r13
movq	%r12, %r8
testq	%r13, %r13
addl	$1, %r10d
leaq	-16(%r13), %r9
movslq	%ebx, %rax
movq	%r9, (%rcx)
salq	$3, %rcx
movq	%r9, -24(%rsp)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
leaq	(%r9,%r8), %rdi
testq	%r15, %r15
movq	%rdi, (%r15)
leaq	-32(%r9,%rcx), %rbx
lfence
testl	%esi, %eax
subl	$1, %esi
shrl	%eax
movl	%r10d, %r8d
movq	-24(%rsp), %r12
leaq	-40(%r13,%r8), %r13
movq	%r8, -16(%rsp)
movq	%r13, -8(%rsp)
movq	-40(%r12), %r11
subq	%r13, %r15
leaq	(%r15,%r11), %r12
leaq	(%r11,%r13), %r8
movq	%rax, %r11
movq	%r13, %rbx
leaq	(%r13,%r8), %r13
addq	$8, %r10
movq	%rbx, -32(%r10)
testq	%rax, %r12
movq	%r15, (%r10)
addq	$8, %r8
movl	$0, (%r13)
leaq	-48(%r13), %rbx
cmpq	%rbx, -8(%rsp)
movq	(%rbp), %r15
movq	-32(%rbp), %r13
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
