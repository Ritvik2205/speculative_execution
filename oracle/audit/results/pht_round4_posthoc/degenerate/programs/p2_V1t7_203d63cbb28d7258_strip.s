	.file	"gen_spec_p2_V1t7_203d63cbb28d7258.c"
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
movq	%rdi, %rdx
andq	$256, %rsi
movq	%r10, %r8
movl	$8, %r8d
movq	%rax, (%rdx)
subq	%r9, %rbx
movq	(%rsi), %r13
subq	%r12, %rcx
addl	$32, %edx
movq	%r11, (%r9)
shrl	$0xff, %ecx
movq	%r11, (%rcx)
movl	(%r11), %r8d
movq	(%rsi), %rdx
movl	(%rbx), %edx
movq	(%rcx), %r10
movl	$32, %r8d
movq	%rcx, (%rax)
movl	(%rsi), %r10d
movq	(%r11), %rbx
movl	$0xff, %r12d
movq	%rbx, (%rcx)
movq	(%r9), %rdx
movl	(%r10), %eax
movl	$0, %r13d
movq	%r12, (%r11)
movq	(%rbx), %r10
movq	%rsi, (%r12)
testq	%rsi, %r11
cmpq	$8, (%rcx)
cmpq	$256, (%r12)
testq	%rbx, %r13
movl	(%r11), %r10d
movq	(%rcx), %r10
movl	(%rax), %esi
movq	(%rcx), %r12
movq	(%r12), %rcx
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc1_gen_spec_end:
addq	%r12, %rcx
movl	(%r11), %r12d
lfence
movq	(%rcx), %rbx
movq	(%rbx), %rdi
addq	%rbx, %rdi
movl	(%r11), %r9d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%rdi, %rdx
andq	$256, %rsi
movq	%r10, %r8
movl	$8, %r8d
movq	%rax, (%rdx)
subq	%r9, %rbx
movq	(%rsi), %r13
subq	%r12, %rcx
addl	$32, %edx
movq	%r11, (%r9)
shrl	$0xff, %ecx
movq	%r11, (%rcx)
movl	(%r11), %r8d
movq	(%rsi), %rdx
movl	(%rbx), %edx
movq	(%rcx), %r10
movl	$32, %r8d
movq	%rcx, (%rax)
movl	(%rsi), %r10d
movq	(%r11), %rbx
movl	$0xff, %r12d
movq	%rbx, (%rcx)
movq	(%r9), %rdx
movl	(%r10), %eax
movl	$0, %r13d
movq	%r12, (%r11)
movq	(%rbx), %r10
movq	%rsi, (%r12)
testq	%rsi, %r11
cmpq	$8, (%rcx)
cmpq	$256, (%r12)
testq	%rbx, %r13
movl	(%r11), %r10d
movq	(%rcx), %r10
movl	(%rax), %esi
movq	(%rcx), %r12
movq	(%r12), %rcx
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc0_gen_spec_end:
addq	%r12, %rcx
movl	(%r11), %r12d
lfence
movq	(%rcx), %rbx
movq	(%rbx), %rdi
addq	%rbx, %rdi
movl	(%r11), %r9d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
