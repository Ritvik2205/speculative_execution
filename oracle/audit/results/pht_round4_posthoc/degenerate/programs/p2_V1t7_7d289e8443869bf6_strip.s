	.file	"gen_spec_p2_V1t7_7d289e8443869bf6.c"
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
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc1_gen_spec_end:
lfence
movl	%r12d, %edi
movl	(%rbx), %r13d
cmpl	$256, %r11d
addq	$0, %rbx
movl	(%rsi), %edi
movq	%r13, %rbx
testl	%eax, %ecx
cmpl	$8, %edx
xorl	%r9d, %edx
xorl	%r9d, %r11d
xorl	%r12d, %r8d
movl	%r10d, %r9d
movq	%rcx, %rdx
movq	%rax, %r11
cmpq	%r9, (%rbx)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc0_gen_spec_end:
lfence
movl	%r12d, %edi
movl	(%rbx), %r13d
cmpl	$256, %r11d
addq	$0, %rbx
movl	(%rsi), %edi
movq	%r13, %rbx
testl	%eax, %ecx
cmpl	$8, %edx
xorl	%r9d, %edx
xorl	%r9d, %r11d
xorl	%r12d, %r8d
movl	%r10d, %r9d
movq	%rcx, %rdx
movq	%rax, %r11
cmpq	%r9, (%rbx)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
