	.file	"gen_spec_p2_V1t7_2ae47cae51635cfd.c"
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
movq	(%rdx), %r9
movq	(%r10), %rcx
addq	$0xff, %rdx
cmpq	%r8, %r10
subq	%rdx, %rdi
leaq	(%r10,%rdi), %r9
addq	$1, %r11
cmpq	%r9, %r10
movq	%r12, %rbx
testq	%rcx, %r13
addl	$1, %r10d
leaq	(%rsi), %rdi
movslq	%eax, %r9
movq	%r8, (%rdx)
salq	$0, %r11
movq	%rcx, (%rax)
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
leaq	(%r8,%r9), %rdi
testq	%r8, %r9
movq	%rax, (%rdi)
leaq	(%r9,%r13), %r12
lfence
testl	%r11d, %eax
subl	$1, %eax
addq	$64, %r11
movl	%r10d, %edx
movq	(%rcx), %r8
leaq	(%r8,%rcx), %r12
movq	%rsi, (%r10)
movq	%rdx, (%r13)
movq	(%rbx), %rdi
subq	%rcx, %r12
leaq	(%rdx,%rsi), %rcx
leaq	(%rax,%rbx), %r11
movq	%rsi, %rdi
movq	%r13, %r10
leaq	(%rax,%r9), %r11
addq	$64, %rax
movq	%rcx, (%r13)
testq	%rax, %r11
movq	%r8, (%rdi)
addq	$1, %rdi
movl	$0, (%r12)
leaq	(%r9), %r11
addq	$256, %rsi
cmpq	%r8, (%rax)
movq	(%r8), %r10
movq	(%r9), %rcx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	(%rdx), %r9
movq	(%r10), %rcx
addq	$0xff, %rdx
cmpq	%r8, %r10
subq	%rdx, %rdi
leaq	(%r10,%rdi), %r9
addq	$1, %r11
cmpq	%r9, %r10
movq	%r12, %rbx
testq	%rcx, %r13
addl	$1, %r10d
leaq	(%rsi), %rdi
movslq	%eax, %r9
movq	%r8, (%rdx)
salq	$0, %r11
movq	%rcx, (%rax)
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
leaq	(%r8,%r9), %rdi
testq	%r8, %r9
movq	%rax, (%rdi)
leaq	(%r9,%r13), %r12
lfence
testl	%r11d, %eax
subl	$1, %eax
addq	$64, %r11
movl	%r10d, %edx
movq	(%rcx), %r8
leaq	(%r8,%rcx), %r12
movq	%rsi, (%r10)
movq	%rdx, (%r13)
movq	(%rbx), %rdi
subq	%rcx, %r12
leaq	(%rdx,%rsi), %rcx
leaq	(%rax,%rbx), %r11
movq	%rsi, %rdi
movq	%r13, %r10
leaq	(%rax,%r9), %r11
addq	$64, %rax
movq	%rcx, (%r13)
testq	%rax, %r11
movq	%r8, (%rdi)
addq	$1, %rdi
movl	$0, (%r12)
leaq	(%r9), %r11
addq	$256, %rsi
cmpq	%r8, (%rax)
movq	(%r8), %r10
movq	(%r9), %rcx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
