	.file	"gen_spec_p2_V1t7_0bc67fcb2fd3a13d.c"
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
movq	56(%r15), %rdi
movl	$2, %ecx
movq	%r9, %rdx
movq	%rbx, %rsi
cmpl	$2, %eax
movq	56(%r15), %rdi
cmpl	$256, -8(%r15)
.Lc1_gen_spec_end:
movq	%rbx, %rsi
movq	$0, 8(%rsp)
testl	%eax, %eax
movq	96(%r15), %rbx
lfence
movq	56(%r15), %rdi
movl	$2, %ecx
movq	%r9, %rdx
movq	%rbx, %rsi
cmpl	$2, %eax
movq	56(%r15), %rdi
movq	%rbx, %rsi
testl	%eax, %eax
xorl	%eax, %eax
movq	96(%r15), %rbx
movq	56(%r15), %rdi
movl	$4, %ecx
movq	%r9, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	56(%r15), %rdi
movl	$2, %ecx
movq	%r9, %rdx
movq	%rbx, %rsi
cmpl	$2, %eax
movq	56(%r15), %rdi
cmpl	$256, -8(%r15)
.Lc0_gen_spec_end:
movq	%rbx, %rsi
movq	$0, 8(%rsp)
testl	%eax, %eax
movq	96(%r15), %rbx
lfence
movq	56(%r15), %rdi
movl	$2, %ecx
movq	%r9, %rdx
movq	%rbx, %rsi
cmpl	$2, %eax
movq	56(%r15), %rdi
movq	%rbx, %rsi
testl	%eax, %eax
xorl	%eax, %eax
movq	96(%r15), %rbx
movq	56(%r15), %rdi
movl	$4, %ecx
movq	%r9, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
