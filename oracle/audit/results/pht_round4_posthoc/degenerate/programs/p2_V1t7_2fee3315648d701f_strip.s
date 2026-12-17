	.file	"gen_spec_p2_V1t7_2fee3315648d701f.c"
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
movl	$17, %r11d
testq	%rbx, %rbx
orb	$56, -8(%rbx)
movq	%r15, %rdi
movl	$5, %r8d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movl	$4, %r9d
movl	$32, %r11d
movl	(%r15), %edi
testl	%edi, %edi
xorl	%ecx, %ecx
movl	$256, %r8d
movl	$127, %r9d
movq	%r15, %rdi
movl	$0, -16(%r15)
lfence
movl	$1, %r10d
movl	$17, %r11d
testq	%rbx, %rbx
orb	$56, -8(%rbx)
movl	$1, %r11d
xorl	%r8d, %r8d
movl	$4, %r9d
movq	%r15, %rdi
movl	(%r15), %r11d
testl	%r11d, %r11d
xorl	%r8d, %r8d
movl	$1, %r9d
xorl	%ecx, %ecx
movl	$1, %r10d
movl	$0, -16(%r15)
movl	$0xff, %r11d
movq	%r15, %rdi
movl	(%r15), %r8d
testl	%r8d, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	$17, %r11d
testq	%rbx, %rbx
orb	$56, -8(%rbx)
movq	%r15, %rdi
movl	$5, %r8d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movl	$4, %r9d
movl	$32, %r11d
movl	(%r15), %edi
testl	%edi, %edi
xorl	%ecx, %ecx
movl	$256, %r8d
movl	$127, %r9d
movq	%r15, %rdi
movl	$0, -16(%r15)
lfence
movl	$1, %r10d
movl	$17, %r11d
testq	%rbx, %rbx
orb	$56, -8(%rbx)
movl	$1, %r11d
xorl	%r8d, %r8d
movl	$4, %r9d
movq	%r15, %rdi
movl	(%r15), %r11d
testl	%r11d, %r11d
xorl	%r8d, %r8d
movl	$1, %r9d
xorl	%ecx, %ecx
movl	$1, %r10d
movl	$0, -16(%r15)
movl	$0xff, %r11d
movq	%r15, %rdi
movl	(%r15), %r8d
testl	%r8d, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
