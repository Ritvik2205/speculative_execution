	.file	"gen_spec_p2_V1t7_19b77a20fbeaf630.c"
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
movq	%r10, %rax
movl	(%r11), %eax
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
lfence
movq	(%r13), %r8
movq	(%r10), %rdi
addq	$256, %rdx
cmpl	$64, %r12d
testl	%r12d, %ebx
movl	(%rbx), %r11d
testl	%r11d, %ecx
movl	(%rsi), %r8d
movq	(%r9), %r11
testl	%edx, %r9d
cmpq	%rcx, %r12
movl	(%r11), %ecx
addq	$0xff, %rcx
testl	%r12d, %eax
cmpq	%rdi, %rcx
cmpb	$1, (%r10)
cmpq	%rdi, %r12
cmpb	$256, (%rbx)
testb	$32, (%rbx)
movl	(%r13), %r12d
subl	$16, %r10d
cmpl	$16, %esi
cmpl	$0xff, (%r11)
addq	$1, %rdx
cmpq	%rax, %r13
addq	$8, %rsi
cmpq	%r10, %rdi
movzbl	(%rdx), %r12d
andl	$0xff, %esi
cmpq	%r13, %rbx
movl	$16, %ecx
movq	(%rax), %r13
movl	%ebx, %r10d
testq	%r13, %rsi
movq	(%rdi), %rsi
movq	(%r9), %rax
movq	%rdi, (%r8)
movq	(%r12), %rdx
testq	%rdi, %r8
movl	%edi, %r9d
movq	(%rdx), %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r10, %rax
movl	(%r11), %eax
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
lfence
movq	(%r13), %r8
movq	(%r10), %rdi
addq	$256, %rdx
cmpl	$64, %r12d
testl	%r12d, %ebx
movl	(%rbx), %r11d
testl	%r11d, %ecx
movl	(%rsi), %r8d
movq	(%r9), %r11
testl	%edx, %r9d
cmpq	%rcx, %r12
movl	(%r11), %ecx
addq	$0xff, %rcx
testl	%r12d, %eax
cmpq	%rdi, %rcx
cmpb	$1, (%r10)
cmpq	%rdi, %r12
cmpb	$256, (%rbx)
testb	$32, (%rbx)
movl	(%r13), %r12d
subl	$16, %r10d
cmpl	$16, %esi
cmpl	$0xff, (%r11)
addq	$1, %rdx
cmpq	%rax, %r13
addq	$8, %rsi
cmpq	%r10, %rdi
movzbl	(%rdx), %r12d
andl	$0xff, %esi
cmpq	%r13, %rbx
movl	$16, %ecx
movq	(%rax), %r13
movl	%ebx, %r10d
testq	%r13, %rsi
movq	(%rdi), %rsi
movq	(%r9), %rax
movq	%rdi, (%r8)
movq	(%r12), %rdx
testq	%rdi, %r8
movl	%edi, %r9d
movq	(%rdx), %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
