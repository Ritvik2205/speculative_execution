	.file	"gen_spec_p2_V1t7_c2a403aadf810183.c"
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
movq	%rdx, %r12
movq	%rdi, %r9
leaq	(%r8), %rcx
movl	$32, %r9d
xorl	%edx, %r12d
subq	$4096, %rax
movq	%r9, (%rdx)
movl	%r8d, %edx
movl	$4096, (%r11)
movl	(%rdi), %eax
movl	$8, %r13d
cmpl	$0, %r11d
subl	$32, %eax
cmpl	$0, %eax
orl	%r8d, %r12d
movl	(%r15), %r12d
testl	%r12d, %r12d
.Lc1_gen_spec_end:
andl	$4096, %r9d
leaq	(%rdi,%r13), %rax
movq	%r10, %r8
movl	(%rbx), %r9d
lfence
cmpl	$4096, %r13d
cmpl	$0, %edi
subl	$0, %eax
cmpl	$0xff, %r12d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rdx, %r12
movq	%rdi, %r9
leaq	(%r8), %rcx
movl	$32, %r9d
xorl	%edx, %r12d
subq	$4096, %rax
movq	%r9, (%rdx)
movl	%r8d, %edx
movl	$4096, (%r11)
movl	(%rdi), %eax
movl	$8, %r13d
cmpl	$0, %r11d
subl	$32, %eax
cmpl	$0, %eax
orl	%r8d, %r12d
movl	(%r15), %r12d
testl	%r12d, %r12d
.Lc0_gen_spec_end:
andl	$4096, %r9d
leaq	(%rdi,%r13), %rax
movq	%r10, %r8
movl	(%rbx), %r9d
lfence
cmpl	$4096, %r13d
cmpl	$0, %edi
subl	$0, %eax
cmpl	$0xff, %r12d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
