	.file	"gen_spec_p2_V1t7_a45c7559dded1e8e.c"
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
testq	%rdx, %rdx
testq	%r9, %r9
subl	$6, %r11d
cmpw	$1, %r11w
cmpl	$2, %ebx
movq	%r9, %rdx
movl	%esi, %edx
leaq	-2064(%rbp), %r11
movl	$1, %ecx
xorl	%ecx, %edi
xorl	%esi, %r9d
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
cmpl	$4, %ebx
cmpl	$3, %ebx
movl	-2072(%rbp), %r11d
lfence
cmpl	$8, %r11d
movq	-2080(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2056(%rbp), %rdx
movl	-2072(%rbp), %r11d
cmpl	$8, %r11d
movq	-2088(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2096(%rbp), %rdx
movl	-2072(%rbp), %r11d
cmpl	$8, %r11d
movq	-2104(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2112(%rbp), %rdx
movq	-2272(%rbp), %rdx
movq	(%rcx), %rdx
movq	-2192(%rbp), %rbx
leaq	-2232(%rbp), %r11
xorl	%r9d, %eax
movl	$1, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
testq	%rdx, %rdx
testq	%r9, %r9
subl	$6, %r11d
cmpw	$1, %r11w
cmpl	$2, %ebx
movq	%r9, %rdx
movl	%esi, %edx
leaq	-2064(%rbp), %r11
movl	$1, %ecx
xorl	%ecx, %edi
xorl	%esi, %r9d
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
cmpl	$4, %ebx
cmpl	$3, %ebx
movl	-2072(%rbp), %r11d
lfence
cmpl	$8, %r11d
movq	-2080(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2056(%rbp), %rdx
movl	-2072(%rbp), %r11d
cmpl	$8, %r11d
movq	-2088(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2096(%rbp), %rdx
movl	-2072(%rbp), %r11d
cmpl	$8, %r11d
movq	-2104(%rbp), %rdx
cmpl	$16, %r11d
cmovne	-2112(%rbp), %rdx
movq	-2272(%rbp), %rdx
movq	(%rcx), %rdx
movq	-2192(%rbp), %rbx
leaq	-2232(%rbp), %r11
xorl	%r9d, %eax
movl	$1, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
