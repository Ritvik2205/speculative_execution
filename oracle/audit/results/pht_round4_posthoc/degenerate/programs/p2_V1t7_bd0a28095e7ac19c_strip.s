	.file	"gen_spec_p2_V1t7_bd0a28095e7ac19c.c"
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
movl	16(%r15), %esi
testl	%esi, %esi
cmpl	$255, 92(%r15)
movl	96(%r15), %ecx
testl	%ecx, %ecx
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
movl	%ebp, %eax
cmpl	$2, %esi
lfence
movl	8(%rdi), %eax
cmpl	%eax, 16(%r15)
movq	%r15, %rdi
testb	%al, %al
movl	16(%r15), %edx
testl	%edx, %edx
cmpl	$255, 92(%r15)
movl	96(%r15), %eax
testl	%eax, %eax
movl	%ebp, %eax
movl	%ebp, %eax
movl	116(%r15), %eax
cmpl	%eax, 120(%r15)
movl	$2, 8(%r15)
movl	116(%r15), %eax
cmpl	%eax, 120(%r15)
movl	$1, 8(%r15)
movl	8(%rdi), %edx
movl	$3, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	16(%r15), %esi
testl	%esi, %esi
cmpl	$255, 92(%r15)
movl	96(%r15), %ecx
testl	%ecx, %ecx
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
movl	%ebp, %eax
cmpl	$2, %esi
lfence
movl	8(%rdi), %eax
cmpl	%eax, 16(%r15)
movq	%r15, %rdi
testb	%al, %al
movl	16(%r15), %edx
testl	%edx, %edx
cmpl	$255, 92(%r15)
movl	96(%r15), %eax
testl	%eax, %eax
movl	%ebp, %eax
movl	%ebp, %eax
movl	116(%r15), %eax
cmpl	%eax, 120(%r15)
movl	$2, 8(%r15)
movl	116(%r15), %eax
cmpl	%eax, 120(%r15)
movl	$1, 8(%r15)
movl	8(%rdi), %edx
movl	$3, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
