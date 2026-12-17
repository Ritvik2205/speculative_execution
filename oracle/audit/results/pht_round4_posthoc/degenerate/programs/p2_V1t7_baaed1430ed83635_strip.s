	.file	"gen_spec_p2_V1t7_baaed1430ed83635.c"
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
movq %r15, 48(%rsp)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
movq	%rbp, %rdx
lfence
movl	31264(%rsp), %ecx
movq	32(%rsp), %rcx
movq	312(%rsp), %rsi
cmpl	$-1, %eax
testl	%r8d, %r8d
movl	8(%rsp), %edx
testl	%edx, %edx
movl	372(%rsp), %esi
movq	296(%rsp), %rdx
testl	%esi, %esi
movl	20(%rsp), %eax
testl	%eax, %eax
cmpq	%rbp, %rbx
cmpb	$13, -1(%rbp)
cmpb	$10, 0(%rbp)
testb	$8, 105(%r13)
movl	372(%rsp), %eax
subl	$1, %eax
cmpl	$1, %eax
cmpl	$2, 376(%rsp)
cmpq	%rbp, %rbx
movzbl	0(%rbp), %eax
andl	$-64, %eax
cmpb	$-128, %al
cmpq	%rbp, %rbx
movl	$-1, %ecx
movq	432(%rsp), %rdi
movl	%ecx, %ebx
testq	%rdi, %rdi
movq	(%rdi), %rax
movq	272(%rsp), %rsi
movq	%rax, 432(%rsp)
movq	432(%rsp), %rdi
testq	%rdi, %rdi
movl	%ebx, %ecx
movq	31160(%rsp), %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, 48(%rsp)
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
movq	%rbp, %rdx
lfence
movl	31264(%rsp), %ecx
movq	32(%rsp), %rcx
movq	312(%rsp), %rsi
cmpl	$-1, %eax
testl	%r8d, %r8d
movl	8(%rsp), %edx
testl	%edx, %edx
movl	372(%rsp), %esi
movq	296(%rsp), %rdx
testl	%esi, %esi
movl	20(%rsp), %eax
testl	%eax, %eax
cmpq	%rbp, %rbx
cmpb	$13, -1(%rbp)
cmpb	$10, 0(%rbp)
testb	$8, 105(%r13)
movl	372(%rsp), %eax
subl	$1, %eax
cmpl	$1, %eax
cmpl	$2, 376(%rsp)
cmpq	%rbp, %rbx
movzbl	0(%rbp), %eax
andl	$-64, %eax
cmpb	$-128, %al
cmpq	%rbp, %rbx
movl	$-1, %ecx
movq	432(%rsp), %rdi
movl	%ecx, %ebx
testq	%rdi, %rdi
movq	(%rdi), %rax
movq	272(%rsp), %rsi
movq	%rax, 432(%rsp)
movq	432(%rsp), %rdi
testq	%rdi, %rdi
movl	%ebx, %ecx
movq	31160(%rsp), %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
