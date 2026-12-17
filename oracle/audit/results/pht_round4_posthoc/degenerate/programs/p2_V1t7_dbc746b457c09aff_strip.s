	.file	"gen_spec_p2_V1t7_dbc746b457c09aff.c"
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
andl	%ecx, %r12d
movzwl	(%rdx), %ecx
testb	%cl, %sil
movq	$4096, (%r9)
movl	%r13d, %r11d
movl	$4096, %edx
shrl	$1, %ecx
cmpl	$8, %ecx
addq	%rdx, %r12
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
movl	$0, %edi
movq	(%r10), %r13
addq	$64, %r13
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
andl	%ecx, %r12d
movzwl	(%rdx), %ecx
testb	%cl, %sil
movq	$4096, (%r9)
movl	%r13d, %r11d
movl	$4096, %edx
shrl	$1, %ecx
cmpl	$8, %ecx
addq	%rdx, %r12
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
movl	$0, %edi
movq	(%r10), %r13
addq	$64, %r13
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
