	.file	"gen_spec_p2_V1t7_45daa0cb9b703da4.c"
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
negl	%r13d
movq	-8(%rsp), %rcx
addl	$0, %eax
movl	%eax, -2072(%rbp)
cltq
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
lfence
movl	%r10d, (%r9,%rax)
movq	-8(%r8), %rax
movl	-40(%rax), %edx
movl	-56(%r13), %r10d
xorl	%r12d, %r8d
movq	%rax, -32(%rsp)
movw	%r12w, -184(%r15,%r10)
leaq	fn_target, %r13
cmpl	$32, %r12d
movq	-2288(%rbp), %rax
movslq	%r12d, %rdx
xorl	%r10d, %r13d
movl	$0, (%rsp)
movq	-2176(%rbp), %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
negl	%r13d
movq	-8(%rsp), %rcx
addl	$0, %eax
movl	%eax, -2072(%rbp)
cltq
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
lfence
movl	%r10d, (%r9,%rax)
movq	-8(%r8), %rax
movl	-40(%rax), %edx
movl	-56(%r13), %r10d
xorl	%r12d, %r8d
movq	%rax, -32(%rsp)
movw	%r12w, -184(%r15,%r10)
leaq	fn_target, %r13
cmpl	$32, %r12d
movq	-2288(%rbp), %rax
movslq	%r12d, %rdx
xorl	%r10d, %r13d
movl	$0, (%rsp)
movq	-2176(%rbp), %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
