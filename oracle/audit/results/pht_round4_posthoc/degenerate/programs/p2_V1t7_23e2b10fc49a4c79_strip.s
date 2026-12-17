	.file	"gen_spec_p2_V1t7_23e2b10fc49a4c79.c"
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
xorl	%r9d, %r9d
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
movl	$1, %r8d
xorl	%ecx, %ecx
movl	$1, %edx
movl	$66, %esi
movq	%r15, %rdi
movl	(%r15), %r10d
testl	%r10d, %r10d
xorl	%r9d, %r9d
movl	$3, %ecx
lfence
movl	$127, %edx
movq	%r15, %rdi
movl	$0, 144(%r15)
movl	$1, %r8d
movl	$17, %esi
testq	%rax, %rax
orb	$56, 1(%rax)
movq	%r15, %rdi
movl	$5, %ecx
movl	$4, %edx
movl	$32, %esi
movl	(%r15), %edi
testl	%edi, %edi
xorl	%r9d, %r9d
movl	$123, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
xorl	%r9d, %r9d
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
movl	$1, %r8d
xorl	%ecx, %ecx
movl	$1, %edx
movl	$66, %esi
movq	%r15, %rdi
movl	(%r15), %r10d
testl	%r10d, %r10d
xorl	%r9d, %r9d
movl	$3, %ecx
lfence
movl	$127, %edx
movq	%r15, %rdi
movl	$0, 144(%r15)
movl	$1, %r8d
movl	$17, %esi
testq	%rax, %rax
orb	$56, 1(%rax)
movq	%r15, %rdi
movl	$5, %ecx
movl	$4, %edx
movl	$32, %esi
movl	(%r15), %edi
testl	%edi, %edi
xorl	%r9d, %r9d
movl	$123, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
