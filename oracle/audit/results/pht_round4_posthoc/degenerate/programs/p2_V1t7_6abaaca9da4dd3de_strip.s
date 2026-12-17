	.file	"gen_spec_p2_V1t7_6abaaca9da4dd3de.c"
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
xorl	%r12d, %r12d
movl	$1, %edx
xorl	%ebx, %ebx
movl	$1, %esi
movl	$8, %eax
movq	%r15, %r11
movl	(%r15), %r12d
testl	%ecx, %r9d
xorl	%r12d, %r12d
movl	$3, %ebx
movl	$127, %esi
movq	%r15, %r11
movl	$0, -8(%r15)
movl	$1, %edx
movl	$17, %eax
testq	%r13, %rdx
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc1_gen_spec_end:
lfence
orb	$56, -16(%rbx)
movq	%r15, %r11
movl	$5, %ebx
movl	$4, %esi
movl	$32, %eax
movl	(%r15), %r11d
testl	%r11d, %r11d
xorl	%r12d, %r12d
movl	$256, %ebx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
xorl	%r12d, %r12d
movl	$1, %edx
xorl	%ebx, %ebx
movl	$1, %esi
movl	$8, %eax
movq	%r15, %r11
movl	(%r15), %r12d
testl	%ecx, %r9d
xorl	%r12d, %r12d
movl	$3, %ebx
movl	$127, %esi
movq	%r15, %r11
movl	$0, -8(%r15)
movl	$1, %edx
movl	$17, %eax
testq	%r13, %rdx
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc0_gen_spec_end:
lfence
orb	$56, -16(%rbx)
movq	%r15, %r11
movl	$5, %ebx
movl	$4, %esi
movl	$32, %eax
movl	(%r15), %r11d
testl	%r11d, %r11d
xorl	%r12d, %r12d
movl	$256, %ebx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
