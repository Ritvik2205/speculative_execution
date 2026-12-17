	.file	"gen_spec_p2_V1t7_acfa40a30b749ca6.c"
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
movq %r15, 96(%rsp)
salq	$8, %rax
orq	%rdi, %rdx
orq	%rcx, %rax
movl	72(%rsp), %ecx
salq	$8, %rdx
salq	$8, %rax
orq	%rsi, %rdx
orq	%rbp, %rax
movzbl	%ch, %ecx
salq	$8, %rdx
salq	$8, %rax
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc1_gen_spec_end:
orq	%rdi, %rdx
movq	104(%rsp), %rdi
orq	%rcx, %rax
movzbl	76(%rsp), %ecx
salq	$8, %rdx
salq	$8, %rax
orq	%rsi, %rdx
movl	$1, %esi
lfence
orq	%rcx, %rax
movl	68(%rsp), %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 96(%rsp)
salq	$8, %rax
orq	%rdi, %rdx
orq	%rcx, %rax
movl	72(%rsp), %ecx
salq	$8, %rdx
salq	$8, %rax
orq	%rsi, %rdx
orq	%rbp, %rax
movzbl	%ch, %ecx
salq	$8, %rdx
salq	$8, %rax
leaq	-8(%r15), %r13
cmpb	$5, (%r13,%r9)
.Lc0_gen_spec_end:
orq	%rdi, %rdx
movq	104(%rsp), %rdi
orq	%rcx, %rax
movzbl	76(%rsp), %ecx
salq	$8, %rdx
salq	$8, %rax
orq	%rsi, %rdx
movl	$1, %esi
lfence
orq	%rcx, %rax
movl	68(%rsp), %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
