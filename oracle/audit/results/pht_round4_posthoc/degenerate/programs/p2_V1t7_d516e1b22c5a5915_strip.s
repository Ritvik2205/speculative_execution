	.file	"gen_spec_p2_V1t7_d516e1b22c5a5915.c"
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
orl	$2, %ecx
xorb	%r10b, %dl
movl	%esi, %r10d
xorl	%edi, %r10d
movb	%dl, -16(%rsp)
shrq	$8, %rdi
movl	%esi, %edx
movzbl	%r10b, %r10d
movl	(%rbp,%r10), %r10d
xorq	%rdi, %r10
movzbl	%r10b, %edi
addq	%rdi, %r9
imulq	$0, %r9, %r9
leaq	-24(%r9), %rdx
movq	%r8, %r9
shrq	$24, %r9
movq	%r9, %rdi
xorl	%edi, %edi
shrq	$8, %r12
movzbl	%dil, %edi
shrq	$16, %rsi
movl	(%rbp,%rdi), %edi
xorq	%r12, %rdi
movl	%ecx, %r8d
xorl	$1, %edx
imull	%ecx, %r13d
movl	%r10d, %ecx
shrq	$8, %r10
xorl	%ecx, %ecx
movzbl	%cl, %ecx
movl	%r8d, %r9d
movzwl	%di, %ebx
xorb	%r9b, %dl
orl	$2, %edi
movb	%dl, -32(%rsp)
cmpl	$0, -64(%r15)
.Lc1_gen_spec_end:
movl	(%rbp,%rcx), %esi
movl	%ebx, %edx
xorq	%r10, %rsi
movzbl	%sil, %ecx
addq	%r8, %rcx
imulq	$16, %rcx, %rcx
addq	$1, %rcx
movq	%rcx, %r9
shrq	$24, %r9
xorl	%edi, %r9d
shrq	$8, %rdi
movzbl	%r9b, %r9d
movl	(%rbp,%r9), %r10d
movl	%edi, %r9d
xorl	$1, %r9d
lfence
imull	%r10d, %r9d
xorq	%rdi, %r10
movq	-8(%rsp), %rbx
movzwl	%r10w, %edi
orl	$2, %edi
shrq	$24, %rax
xorb	%r9b, %dl
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
orl	$2, %ecx
xorb	%r10b, %dl
movl	%esi, %r10d
xorl	%edi, %r10d
movb	%dl, -16(%rsp)
shrq	$8, %rdi
movl	%esi, %edx
movzbl	%r10b, %r10d
movl	(%rbp,%r10), %r10d
xorq	%rdi, %r10
movzbl	%r10b, %edi
addq	%rdi, %r9
imulq	$0, %r9, %r9
leaq	-24(%r9), %rdx
movq	%r8, %r9
shrq	$24, %r9
movq	%r9, %rdi
xorl	%edi, %edi
shrq	$8, %r12
movzbl	%dil, %edi
shrq	$16, %rsi
movl	(%rbp,%rdi), %edi
xorq	%r12, %rdi
movl	%ecx, %r8d
xorl	$1, %edx
imull	%ecx, %r13d
movl	%r10d, %ecx
shrq	$8, %r10
xorl	%ecx, %ecx
movzbl	%cl, %ecx
movl	%r8d, %r9d
movzwl	%di, %ebx
xorb	%r9b, %dl
orl	$2, %edi
movb	%dl, -32(%rsp)
cmpl	$0, -64(%r15)
.Lc0_gen_spec_end:
movl	(%rbp,%rcx), %esi
movl	%ebx, %edx
xorq	%r10, %rsi
movzbl	%sil, %ecx
addq	%r8, %rcx
imulq	$16, %rcx, %rcx
addq	$1, %rcx
movq	%rcx, %r9
shrq	$24, %r9
xorl	%edi, %r9d
shrq	$8, %rdi
movzbl	%r9b, %r9d
movl	(%rbp,%r9), %r10d
movl	%edi, %r9d
xorl	$1, %r9d
lfence
imull	%r10d, %r9d
xorq	%rdi, %r10
movq	-8(%rsp), %rbx
movzwl	%r10w, %edi
orl	$2, %edi
shrq	$24, %rax
xorb	%r9b, %dl
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
