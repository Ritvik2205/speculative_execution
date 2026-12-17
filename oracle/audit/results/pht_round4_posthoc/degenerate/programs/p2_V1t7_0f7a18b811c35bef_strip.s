	.file	"gen_spec_p2_V1t7_0f7a18b811c35bef.c"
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
movl	(%r9), %ebx
movq	(%rcx), %rsi
addl	$1, %ecx
movl	%r8d, (%r10)
cltq
movb	$32, (%rdx,%r8)
movq	%r13, %rax
cmpb	$0, (%r8)
cmpq	%rdx, %rbx
movl	$8, %r11d
leaq	(%r11), %r8
movq	%r10, %rdx
subl	%r12d, %eax
leaq	(%r12,%rcx), %r11
movq	%r12, %r9
movb	%sil, (%r9)
movzbl	(%r10), %r11d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movl	$1, %ebx
leaq	(%r11), %r9
movq	%rax, %rsi
movl	$8, %r11d
movq	%rdi, %rsi
movq	%rbx, %rax
lfence
subl	%edx, %r12d
leaq	(%rax,%r12), %r11
movq	%rdi, %rcx
movb	%r9b, (%rsi)
movzbl	(%rbx), %r12d
movl	$16, %esi
leaq	(%rdx), %r9
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	(%r9), %ebx
movq	(%rcx), %rsi
addl	$1, %ecx
movl	%r8d, (%r10)
cltq
movb	$32, (%rdx,%r8)
movq	%r13, %rax
cmpb	$0, (%r8)
cmpq	%rdx, %rbx
movl	$8, %r11d
leaq	(%r11), %r8
movq	%r10, %rdx
subl	%r12d, %eax
leaq	(%r12,%rcx), %r11
movq	%r12, %r9
movb	%sil, (%r9)
movzbl	(%r10), %r11d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movl	$1, %ebx
leaq	(%r11), %r9
movq	%rax, %rsi
movl	$8, %r11d
movq	%rdi, %rsi
movq	%rbx, %rax
lfence
subl	%edx, %r12d
leaq	(%rax,%r12), %r11
movq	%rdi, %rcx
movb	%r9b, (%rsi)
movzbl	(%rbx), %r12d
movl	$16, %esi
leaq	(%rdx), %r9
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
