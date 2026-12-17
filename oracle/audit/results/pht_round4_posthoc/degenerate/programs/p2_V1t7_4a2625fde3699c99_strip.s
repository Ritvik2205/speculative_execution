	.file	"gen_spec_p2_V1t7_4a2625fde3699c99.c"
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
salq	$64, %rcx
orq	%rbx, %r10
orq	%r13, %r9
movl	(%r12), %ecx
salq	$64, %rax
orq	%rcx, %r13
orq	%rdi, %r8
movzbl	%dl, %r13d
salq	$1, %r10
movq	(%r9), %rcx
orq	%rdx, %r13
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc1_gen_spec_end:
movq	(%rbx), %r12
lfence
orq	%r12, %rdx
movzbl	(%rdi), %r9d
salq	$1, %rsi
salq	$8, %r10
orq	%rdi, %rax
movl	$0xff, %edx
orq	%r8, %rax
movl	(%r8), %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
salq	$64, %rcx
orq	%rbx, %r10
orq	%r13, %r9
movl	(%r12), %ecx
salq	$64, %rax
orq	%rcx, %r13
orq	%rdi, %r8
movzbl	%dl, %r13d
salq	$1, %r10
movq	(%r9), %rcx
orq	%rdx, %r13
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc0_gen_spec_end:
movq	(%rbx), %r12
lfence
orq	%r12, %rdx
movzbl	(%rdi), %r9d
salq	$1, %rsi
salq	$8, %r10
orq	%rdi, %rax
movl	$0xff, %edx
orq	%r8, %rax
movl	(%r8), %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
