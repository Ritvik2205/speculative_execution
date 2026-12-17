	.file	"gen_spec_p2_V1t7_fe266ce468097ce7.c"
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
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
movq	(%rdx), %r12
testq	%rsi, %rax
movl	%r11d, %r8d
addq	$0xff, %rbx
movl	%edi, %esi
lfence
cmpq	%rax, %rbx
movl	(%r12), %r11d
testl	%r8d, %eax
movq	(%r8), %rdx
testq	%r8, %r12
movl	(%r9), %esi
testl	%eax, %edx
cmpq	$16, %r10
movq	(%rbx), %r13
leaq	(%rax), %r13
movl	$0, %ebx
movq	(%rcx), %r9
movq	%r8, (%r12)
movl	%ecx, %esi
testl	%r12d, %r10d
cmpq	$1, (%rax)
movl	$0, %r8d
movq	(%r8), %rsi
movq	(%rcx), %r9
movabsq	$0, %r12
cmpq	%rdi, %r13
leaq	(%r8,%r11), %rdx
movq	%r10, %rdi
movq	(%r11), %rdx
cmovb	%r12, %rax
movq	%r8, %r10
movq	%r10, %r13
subq	%rax, %rsi
movl	%edi, %r10d
addl	%r13d, %ecx
movq	%r11, %rdx
subq	%rdx, %rax
movq	%rdx, (%rbx)
cmpl	$4096, %edi
testl	%edi, %esi
movl	(%rcx), %edx
testl	%r11d, %r8d
movl	(%rsi), %eax
movl	$8, %ebx
movq	(%r11), %r9
leaq	(%rcx), %r9
cmpq	%rdx, %r9
cmovbe	%r8, %rcx
xorl	%r10d, %r13d
movq	%r9, %r12
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
movq	(%rdx), %r12
testq	%rsi, %rax
movl	%r11d, %r8d
addq	$0xff, %rbx
movl	%edi, %esi
lfence
cmpq	%rax, %rbx
movl	(%r12), %r11d
testl	%r8d, %eax
movq	(%r8), %rdx
testq	%r8, %r12
movl	(%r9), %esi
testl	%eax, %edx
cmpq	$16, %r10
movq	(%rbx), %r13
leaq	(%rax), %r13
movl	$0, %ebx
movq	(%rcx), %r9
movq	%r8, (%r12)
movl	%ecx, %esi
testl	%r12d, %r10d
cmpq	$1, (%rax)
movl	$0, %r8d
movq	(%r8), %rsi
movq	(%rcx), %r9
movabsq	$0, %r12
cmpq	%rdi, %r13
leaq	(%r8,%r11), %rdx
movq	%r10, %rdi
movq	(%r11), %rdx
cmovb	%r12, %rax
movq	%r8, %r10
movq	%r10, %r13
subq	%rax, %rsi
movl	%edi, %r10d
addl	%r13d, %ecx
movq	%r11, %rdx
subq	%rdx, %rax
movq	%rdx, (%rbx)
cmpl	$4096, %edi
testl	%edi, %esi
movl	(%rcx), %edx
testl	%r11d, %r8d
movl	(%rsi), %eax
movl	$8, %ebx
movq	(%r11), %r9
leaq	(%rcx), %r9
cmpq	%rdx, %r9
cmovbe	%r8, %rcx
xorl	%r10d, %r13d
movq	%r9, %r12
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
