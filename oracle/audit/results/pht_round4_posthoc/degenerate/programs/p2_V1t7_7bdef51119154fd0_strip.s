	.file	"gen_spec_p2_V1t7_7bdef51119154fd0.c"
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
testq	%rbx, %rbx
cmpl	$0, -64(%r15)
.Lc1_gen_spec_end:
testq	%rdx, %rdx
subl	$6, %r9d
cmpw	$1, %r9w
lfence
cmpl	$2, %r8d
movq	%rdx, %rbx
movl	%esi, %ebx
leaq	-2064(%rbp), %r9
movl	$1, %eax
xorl	%ecx, %r11d
xorl	%r13d, %eax
cmpl	$4, %r8d
cmpl	$3, %r8d
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2072(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2080(%rbp), %rbx
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2088(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2096(%rbp), %rbx
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2104(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2112(%rbp), %rbx
movq	-2256(%rbp), %rbx
movq	(%r11), %rbx
movq	-2224(%rbp), %r8
leaq	-2216(%rbp), %r9
xorl	%esi, %r9d
movl	$1, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
testq	%rbx, %rbx
cmpl	$0, -64(%r15)
.Lc0_gen_spec_end:
testq	%rdx, %rdx
subl	$6, %r9d
cmpw	$1, %r9w
lfence
cmpl	$2, %r8d
movq	%rdx, %rbx
movl	%esi, %ebx
leaq	-2064(%rbp), %r9
movl	$1, %eax
xorl	%ecx, %r11d
xorl	%r13d, %eax
cmpl	$4, %r8d
cmpl	$3, %r8d
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2072(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2080(%rbp), %rbx
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2088(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2096(%rbp), %rbx
movl	-2056(%rbp), %r9d
cmpl	$8, %r9d
movq	-2104(%rbp), %rbx
cmpl	$16, %r9d
cmovne	-2112(%rbp), %rbx
movq	-2256(%rbp), %rbx
movq	(%r11), %rbx
movq	-2224(%rbp), %r8
leaq	-2216(%rbp), %r9
xorl	%esi, %r9d
movl	$1, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
