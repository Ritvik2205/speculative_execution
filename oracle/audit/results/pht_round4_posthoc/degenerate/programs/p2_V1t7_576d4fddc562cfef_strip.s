	.file	"gen_spec_p2_V1t7_576d4fddc562cfef.c"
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
movq	%r15, -2056(%rbp)
testq	%r9, %r9
testq	%rbx, %rbx
subl	$6, %eax
cmpw	$1, %ax
cmpl	$2, %esi
movq	%rbx, %r9
movl	%r11d, %r9d
leaq	-2064(%rbp), %rax
movl	$1, %r8d
xorl	%r11d, %ebx
xorl	%ebx, %r12d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
cmpl	$4, %esi
cmpl	$3, %esi
lfence
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2080(%rbp), %r9
cmpl	$16, %eax
cmovne	-2088(%rbp), %r9
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2096(%rbp), %r9
cmpl	$16, %eax
cmovne	-2056(%rbp), %r9
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2104(%rbp), %r9
cmpl	$16, %eax
cmovne	-2112(%rbp), %r9
movq	-2272(%rbp), %r9
movq	(%rcx), %r9
movq	-2208(%rbp), %rsi
leaq	-2240(%rbp), %rax
xorl	%r8d, %edx
movl	$1, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
testq	%r9, %r9
testq	%rbx, %rbx
subl	$6, %eax
cmpw	$1, %ax
cmpl	$2, %esi
movq	%rbx, %r9
movl	%r11d, %r9d
leaq	-2064(%rbp), %rax
movl	$1, %r8d
xorl	%r11d, %ebx
xorl	%ebx, %r12d
movzwl	-8(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
cmpl	$4, %esi
cmpl	$3, %esi
lfence
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2080(%rbp), %r9
cmpl	$16, %eax
cmovne	-2088(%rbp), %r9
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2096(%rbp), %r9
cmpl	$16, %eax
cmovne	-2056(%rbp), %r9
movl	-2072(%rbp), %eax
cmpl	$8, %eax
movq	-2104(%rbp), %r9
cmpl	$16, %eax
cmovne	-2112(%rbp), %r9
movq	-2272(%rbp), %r9
movq	(%rcx), %r9
movq	-2208(%rbp), %rsi
leaq	-2240(%rbp), %rax
xorl	%r8d, %edx
movl	$1, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
