	.file	"gen_spec_p2_V1t7_d974b583fbdcbb80.c"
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
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movq	%rax, %rdx
subq	$256, %r13
cmpl	$8, (%r13)
lfence
addq	$64, %rdx
movl	$32, %ecx
movl	(%rcx), %esi
movl	%r10d, %esi
testl	%r13d, %eax
movl	(%r13), %r9d
testl	%edx, %eax
cmpl	$8, %ecx
movl	(%r8), %r11d
testl	%r8d, %edx
testl	%r8d, %r11d
movl	(%r10), %r9d
movl	(%rbx), %edx
testl	%ebx, %eax
cmpl	%r13d, %edx
movq	(%r13), %r8
movq	(%r9), %r13
cmpq	%rsi, %r9
leaq	(%rdi), %r13
addl	$8, %esi
movq	%r13, (%rbx)
movl	%ecx, (%r12)
movb	%dl, (%rsi)
movq	(%rax), %rbx
subq	$32, %rbx
movq	%r13, (%r9)
movl	%edx, %r10d
movl	$64, (%r11)
addq	$32, %rsi
movq	(%rcx), %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movq	%rax, %rdx
subq	$256, %r13
cmpl	$8, (%r13)
lfence
addq	$64, %rdx
movl	$32, %ecx
movl	(%rcx), %esi
movl	%r10d, %esi
testl	%r13d, %eax
movl	(%r13), %r9d
testl	%edx, %eax
cmpl	$8, %ecx
movl	(%r8), %r11d
testl	%r8d, %edx
testl	%r8d, %r11d
movl	(%r10), %r9d
movl	(%rbx), %edx
testl	%ebx, %eax
cmpl	%r13d, %edx
movq	(%r13), %r8
movq	(%r9), %r13
cmpq	%rsi, %r9
leaq	(%rdi), %r13
addl	$8, %esi
movq	%r13, (%rbx)
movl	%ecx, (%r12)
movb	%dl, (%rsi)
movq	(%rax), %rbx
subq	$32, %rbx
movq	%r13, (%r9)
movl	%edx, %r10d
movl	$64, (%r11)
addq	$32, %rsi
movq	(%rcx), %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
