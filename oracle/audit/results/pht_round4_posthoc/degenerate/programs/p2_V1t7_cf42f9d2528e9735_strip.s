	.file	"gen_spec_p2_V1t7_cf42f9d2528e9735.c"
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
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
movl	612(%rsp,%r15), %r9d
lfence
cmpb	$1, 592(%rsp,%r15)
movl	600(%rsp,%r15), %rbx
xorl	%r9d, %rbx
leal	-1(%rbx), %eax
testl	%rbx, %eax
movq	40(%rsp), %rdi
movl	%rbx, %eax
movl	(%rdi), %ecx
testl	%ecx, %ecx
xorl	%r9d, %r9d
movl	$1, %r8d
xorl	%ecx, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
movl	612(%rsp,%r15), %r9d
lfence
cmpb	$1, 592(%rsp,%r15)
movl	600(%rsp,%r15), %rbx
xorl	%r9d, %rbx
leal	-1(%rbx), %eax
testl	%rbx, %eax
movq	40(%rsp), %rdi
movl	%rbx, %eax
movl	(%rdi), %ecx
testl	%ecx, %ecx
xorl	%r9d, %r9d
movl	$1, %r8d
xorl	%ecx, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
