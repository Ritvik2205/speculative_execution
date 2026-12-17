	.file	"gen_spec_p2_V1t7_2fad956da268843f.c"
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
testq	%r8, %rdi
testq	%rcx, %r11
cmpl	$256, -8(%r15)
.Lc1_gen_spec_end:
subl	$64, %ecx
cmpl	$64, %ecx
movq	%r12, %r13
movl	%edx, %r12d
leaq	(%rdi), %rax
lfence
movl	$16, %r12d
xorl	%r12d, %r8d
xorl	%eax, %esi
cmpl	$256, %r12d
cmpl	$4096, %edi
movl	(%rcx), %esi
cmpl	$0xff, %edx
movq	(%rcx), %r9
cmpl	$16, %edi
movl	(%r11), %ecx
cmpl	$8, %r11d
movq	(%rax), %rdx
cmpl	$0, %r12d
movl	(%r8), %ecx
cmpl	$64, %eax
movq	(%rax), %r8
cmpl	$32, %eax
movq	(%rax), %rbx
movq	(%rbx), %r12
movq	(%r11), %rcx
leaq	(%rcx), %r13
xorl	%r8d, %eax
movl	$8, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
testq	%r8, %rdi
testq	%rcx, %r11
cmpl	$256, -8(%r15)
.Lc0_gen_spec_end:
subl	$64, %ecx
cmpl	$64, %ecx
movq	%r12, %r13
movl	%edx, %r12d
leaq	(%rdi), %rax
lfence
movl	$16, %r12d
xorl	%r12d, %r8d
xorl	%eax, %esi
cmpl	$256, %r12d
cmpl	$4096, %edi
movl	(%rcx), %esi
cmpl	$0xff, %edx
movq	(%rcx), %r9
cmpl	$16, %edi
movl	(%r11), %ecx
cmpl	$8, %r11d
movq	(%rax), %rdx
cmpl	$0, %r12d
movl	(%r8), %ecx
cmpl	$64, %eax
movq	(%rax), %r8
cmpl	$32, %eax
movq	(%rax), %rbx
movq	(%rbx), %r12
movq	(%r11), %rcx
leaq	(%rcx), %r13
xorl	%r8d, %eax
movl	$8, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
