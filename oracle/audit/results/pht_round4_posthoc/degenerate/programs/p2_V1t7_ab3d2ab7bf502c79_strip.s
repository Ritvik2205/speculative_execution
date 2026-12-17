	.file	"gen_spec_p2_V1t7_ab3d2ab7bf502c79.c"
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
movq	%r15, -8(%rsp)
andl	%edx, %r11d
movzwl	-16(%r8), %edx
andw	$8, %dx
testb	%r11b, %r11b
movq	$0, -24(%rsp)
movl	%r9d, %edx
movl	$1, %r11d
shrl	$5, %edx
sall	%ebx, %r11d
orl	%r11d, -32(%rsp,%rdx)
cmpl	$5, %r8d
movslq	(%rdi,%r8), %rsi
addq	%r11, %rdi
movl	$1, %r8d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
movq	-8(%rsp), %r9
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
andl	%edx, %r11d
movzwl	-16(%r8), %edx
andw	$8, %dx
testb	%r11b, %r11b
movq	$0, -24(%rsp)
movl	%r9d, %edx
movl	$1, %r11d
shrl	$5, %edx
sall	%ebx, %r11d
orl	%r11d, -32(%rsp,%rdx)
cmpl	$5, %r8d
movslq	(%rdi,%r8), %rsi
addq	%r11, %rdi
movl	$1, %r8d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
movq	-8(%rsp), %r9
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
