	.file	"gen_spec_p2_V1t7_55bfd3848a6431b8.c"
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
movq	-8(%r9), %r11
movq	-8(%r15), %rsi
addq	%r12, %r12
movl	-16(%r9), %r12d
movq	-24(%r9), %r11
movq	-24(%r15), %rsi
addq	%r12, %r12
movl	-32(%r9), %r10d
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc1_gen_spec_end:
lfence
movq	-40(%r9), %r11
movq	-40(%r15), %rsi
movq	-48(%r15), %r12
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-8(%r9), %r11
movq	-8(%r15), %rsi
addq	%r12, %r12
movl	-16(%r9), %r12d
movq	-24(%r9), %r11
movq	-24(%r15), %rsi
addq	%r12, %r12
movl	-32(%r9), %r10d
movzbl	(%r15), %ecx
cmpl	%ecx, %edx
.Lc0_gen_spec_end:
lfence
movq	-40(%r9), %r11
movq	-40(%r15), %rsi
movq	-48(%r15), %r12
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
