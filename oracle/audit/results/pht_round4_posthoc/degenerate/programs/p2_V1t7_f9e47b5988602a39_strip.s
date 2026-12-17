	.file	"gen_spec_p2_V1t7_f9e47b5988602a39.c"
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
movq	(%r12), %r11
movq	%rax, (%r8)
leaq	(%rax), %r13
movq	%rax, %r10
movq	%rdx, (%rcx)
movl	%r9d, %ebx
movq	$8, (%r10)
movq	$0, (%rsi)
movl	%eax, %ebx
testl	%esi, %r9d
movq	(%r10), %r13
movq	%r11, (%rsi)
xorl	%ebx, %r8d
movl	$16, (%r11)
movq	%rdi, (%rsi)
xorl	%edi, %edx
movl	$0, (%r13)
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc1_gen_spec_end:
movl	$32, %edx
cmpq	%r9, %r11
cmovbe	%r13, %rax
movl	%r12d, (%r8)
subq	%rdi, %rax
lfence
movq	%rdx, %rbx
movzbl	%r10b, %edx
sall	$0, %r13d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	(%r12), %r11
movq	%rax, (%r8)
leaq	(%rax), %r13
movq	%rax, %r10
movq	%rdx, (%rcx)
movl	%r9d, %ebx
movq	$8, (%r10)
movq	$0, (%rsi)
movl	%eax, %ebx
testl	%esi, %r9d
movq	(%r10), %r13
movq	%r11, (%rsi)
xorl	%ebx, %r8d
movl	$16, (%r11)
movq	%rdi, (%rsi)
xorl	%edi, %edx
movl	$0, (%r13)
movzwl	-32(%r15), %ebx
cmpw	$4, %bx
.Lc0_gen_spec_end:
movl	$32, %edx
cmpq	%r9, %r11
cmovbe	%r13, %rax
movl	%r12d, (%r8)
subq	%rdi, %rax
lfence
movq	%rdx, %rbx
movzbl	%r10b, %edx
sall	$0, %r13d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
