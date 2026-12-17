	.file	"gen_spec_p2_V1t7_2dfa10e9d2925f21.c"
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
testl	%edi, %eax
xorl	%r13d, %r9d
movl	$4096, %r13d
movl	$256, %ebx
movq	%r10, %r8
movl	$4096, (%rcx)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movl	$32, %ecx
movl	$1, %r12d
lfence
testq	%r12, %rcx
movl	$1, %r10d
xorl	%r12d, %r10d
movl	$8, %r8d
movq	%rsi, %rdi
movl	(%rsi), %eax
testl	%r8d, %esi
xorl	%esi, %r11d
movl	$32, %r10d
xorl	%edi, %r8d
movl	$256, %r13d
movl	$8, (%rcx)
movl	$0, %r10d
movq	%rcx, %r13
movl	(%r13), %r11d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testl	%edi, %eax
xorl	%r13d, %r9d
movl	$4096, %r13d
movl	$256, %ebx
movq	%r10, %r8
movl	$4096, (%rcx)
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movl	$32, %ecx
movl	$1, %r12d
lfence
testq	%r12, %rcx
movl	$1, %r10d
xorl	%r12d, %r10d
movl	$8, %r8d
movq	%rsi, %rdi
movl	(%rsi), %eax
testl	%r8d, %esi
xorl	%esi, %r11d
movl	$32, %r10d
xorl	%edi, %r8d
movl	$256, %r13d
movl	$8, (%rcx)
movl	$0, %r10d
movq	%rcx, %r13
movl	(%r13), %r11d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
