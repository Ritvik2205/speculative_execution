	.file	"gen_spec_p2_V1t7_25f746e4271ff13f.c"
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
movl	%r11d, %r13d
movq	%r11, -16(%rsp)
movl	-8(%rsp), %r11d
testq	%r9, %r9
testq	%rbx, %rbx
movl	%eax, %ebx
cmpl	$8, %ebx
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movq	%r10, %r13
lfence
testq	%rsi, %rbx
movl	%edx, %edi
cmpl	$4, %ebx
cmpl	$32, %r11d
testl	%r11d, %r11d
movl	$30, %r12d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movl	%r11d, %r13d
movq	%r11, -16(%rsp)
movl	-8(%rsp), %r11d
testq	%r9, %r9
testq	%rbx, %rbx
movl	%eax, %ebx
cmpl	$8, %ebx
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movq	%r10, %r13
lfence
testq	%rsi, %rbx
movl	%edx, %edi
cmpl	$4, %ebx
cmpl	$32, %r11d
testl	%r11d, %r11d
movl	$30, %r12d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
