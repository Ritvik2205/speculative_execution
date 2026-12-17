	.file	"gen_spec_p2_V1t7_b0e8c55e4e563426.c"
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
cmpq	$8, %r13
movl	(%r10), %edi
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
cmpl	$256, %r11d
cmpl	$4096, (%rbx)
lfence
testq	%rax, %rdx
movq	%rdi, %r13
movl	%r11d, %r12d
movl	%r9d, (%rbx)
movzbl	%r10b, %r9d
movb	%r8b, (%rdi)
movq	%r8, (%rax)
movq	%rbx, %r9
shrq	$64, %rcx
movq	%rax, (%rcx)
testq	%r13, %r8
movq	%rdx, %rax
movq	%r12, (%rsi)
movq	(%rsi), %r9
movl	%ebx, %r8d
movl	%esi, (%r8)
movb	%r11b, (%r13)
movzbl	%r10b, %r11d
movq	%rax, (%r8)
movq	%r10, (%r11)
xorl	%eax, %edx
testq	%r9, %rax
movq	(%r12), %rsi
testq	%rdi, %rcx
movl	(%rdi), %ebx
cmpl	$8, %ebx
cmpl	$4096, (%r11)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpq	$8, %r13
movl	(%r10), %edi
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
cmpl	$256, %r11d
cmpl	$4096, (%rbx)
lfence
testq	%rax, %rdx
movq	%rdi, %r13
movl	%r11d, %r12d
movl	%r9d, (%rbx)
movzbl	%r10b, %r9d
movb	%r8b, (%rdi)
movq	%r8, (%rax)
movq	%rbx, %r9
shrq	$64, %rcx
movq	%rax, (%rcx)
testq	%r13, %r8
movq	%rdx, %rax
movq	%r12, (%rsi)
movq	(%rsi), %r9
movl	%ebx, %r8d
movl	%esi, (%r8)
movb	%r11b, (%r13)
movzbl	%r10b, %r11d
movq	%rax, (%r8)
movq	%r10, (%r11)
xorl	%eax, %edx
testq	%r9, %rax
movq	(%r12), %rsi
testq	%rdi, %rcx
movl	(%rdi), %ebx
cmpl	$8, %ebx
cmpl	$4096, (%r11)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
