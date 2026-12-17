	.file	"gen_spec_p2_V1t7_6f13210f0fbffdc1.c"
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
movq	%rbx, %r11
movq	$1, %r11
movl	$64, %r9d
movq	%rax, %r11
subl	$256, %edi
movb	$1, (%r10,%rdx)
movl	(%rcx), %r13d
movl	%edx, %r9d
testl	%edx, %r12d
movl	(%r13), %r9d
cmpl	%edi, %ecx
cmpb	$32, (%rdx,%rsi)
movl	(%r9), %edi
movslq	%ecx, %rdi
addl	%r10d, %r13d
movl	%eax, (%rcx)
cmpl	%r12d, %edi
addq	$4096, %r13
movl	%edi, %eax
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc1_gen_spec_end:
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rbx, %r11
movq	$1, %r11
movl	$64, %r9d
movq	%rax, %r11
subl	$256, %edi
movb	$1, (%r10,%rdx)
movl	(%rcx), %r13d
movl	%edx, %r9d
testl	%edx, %r12d
movl	(%r13), %r9d
cmpl	%edi, %ecx
cmpb	$32, (%rdx,%rsi)
movl	(%r9), %edi
movslq	%ecx, %rdi
addl	%r10d, %r13d
movl	%eax, (%rcx)
cmpl	%r12d, %edi
addq	$4096, %r13
movl	%edi, %eax
movq	-16(%r15), %r9
cmpq	%r9, %rsi
.Lc0_gen_spec_end:
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
