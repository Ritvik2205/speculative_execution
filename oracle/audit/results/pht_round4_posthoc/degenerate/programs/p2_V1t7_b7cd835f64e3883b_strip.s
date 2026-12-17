	.file	"gen_spec_p2_V1t7_b7cd835f64e3883b.c"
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
negl	%r9d
movq	(%r10), %rcx
addl	$32, %eax
movl	%edi, (%rbx)
cltq
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc1_gen_spec_end:
movl	%edx, (%r13,%r10)
lfence
movq	(%r11), %rdx
movl	(%r9), %r11d
movl	(%rcx), %r8d
movl	(%r9), %r11d
xorl	%eax, %r11d
movq	%rbx, (%r11)
leaq	fn_target, %rbx
cmpl	$1, %r8d
movq	(%r11), %rdi
movslq	%r11d, %r9
xorl	%edi, %r9d
movl	%r10d, %edi
movl	$1, (%rcx)
movq	(%rdi), %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
negl	%r9d
movq	(%r10), %rcx
addl	$32, %eax
movl	%edi, (%rbx)
cltq
movl	-16(%r15), %ebx
testl	%ebx, %ebx
.Lc0_gen_spec_end:
movl	%edx, (%r13,%r10)
lfence
movq	(%r11), %rdx
movl	(%r9), %r11d
movl	(%rcx), %r8d
movl	(%r9), %r11d
xorl	%eax, %r11d
movq	%rbx, (%r11)
leaq	fn_target, %rbx
cmpl	$1, %r8d
movq	(%r11), %rdi
movslq	%r11d, %r9
xorl	%edi, %r9d
movl	%r10d, %edi
movl	$1, (%rcx)
movq	(%rdi), %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
