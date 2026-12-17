	.file	"gen_spec_p2_V1t7_7fc5f9131e75b341.c"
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
movl	$64, %r9d
testq	%rdx, %rbx
cmpq	(%r13), %r10
movl	(%rsi), %ebx
cmpl	$1, %r8d
movl	%r9d, %r10d
movl	(%r12), %ecx
movq	$64, (%rax)
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movq	$1, (%rcx)
movq	$1, (%r8)
movq	$1, (%rsi)
testl	%ebx, %r12d
lfence
andl	$1, %edx
movq	%r13, (%rsi)
movq	(%r8), %rcx
movq	$32, (%r9)
movl	$4096, (%rdi)
movq	%r12, (%rcx)
leaq	(%r12), %r8
movq	%rsi, (%rcx)
movq	%rcx, %rbx
movq	(%rdx), %r13
movq	$32, (%rdi)
movq	%r12, (%r9)
xorl	%r12d, %ebx
movq	$0xff, (%r10)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	$64, %r9d
testq	%rdx, %rbx
cmpq	(%r13), %r10
movl	(%rsi), %ebx
cmpl	$1, %r8d
movl	%r9d, %r10d
movl	(%r12), %ecx
movq	$64, (%rax)
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movq	$1, (%rcx)
movq	$1, (%r8)
movq	$1, (%rsi)
testl	%ebx, %r12d
lfence
andl	$1, %edx
movq	%r13, (%rsi)
movq	(%r8), %rcx
movq	$32, (%r9)
movl	$4096, (%rdi)
movq	%r12, (%rcx)
leaq	(%r12), %r8
movq	%rsi, (%rcx)
movq	%rcx, %rbx
movq	(%rdx), %r13
movq	$32, (%rdi)
movq	%r12, (%r9)
xorl	%r12d, %ebx
movq	$0xff, (%r10)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
