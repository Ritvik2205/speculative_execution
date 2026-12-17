	.file	"gen_spec_p2_V1t7_e4074ada8310d28e.c"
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
cmpl	$0, (%r15)
.Lc1_gen_spec_end:
movl	$8, %r11d
xorl	%r9d, %esi
lfence
movl	%eax, %r12d
subq	$4096, %rbx
movq	%rdi, (%rbx)
leaq	fn_target, %rsi
movl	%edi, %esi
addl	%ecx, %r11d
movslq	%r9d, %r10
movl	%esi, (%r10)
leaq	(%rbx,%rcx), %rsi
movq	(%r10,%rax), %rdi
movq	%rdi, %r8
movq	(%rdi), %rax
movq	%r8, %r13
movl	%edi, %ecx
movq	%rsi, %r10
cmpl	%eax, %r11d
cmovbe	%r10, %rsi
testl	%edi, %esi
cmpl	%r11d, %r13d
movl	%edi, %ebx
subl	%edi, %eax
testl	%r9d, %r12d
movl	%ecx, %r8d
cmpl	%r11d, %esi
movl	$4096, (%r9)
movl	(%rax), %r10d
addq	$64, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
cmpl	$0, (%r15)
.Lc0_gen_spec_end:
movl	$8, %r11d
xorl	%r9d, %esi
lfence
movl	%eax, %r12d
subq	$4096, %rbx
movq	%rdi, (%rbx)
leaq	fn_target, %rsi
movl	%edi, %esi
addl	%ecx, %r11d
movslq	%r9d, %r10
movl	%esi, (%r10)
leaq	(%rbx,%rcx), %rsi
movq	(%r10,%rax), %rdi
movq	%rdi, %r8
movq	(%rdi), %rax
movq	%r8, %r13
movl	%edi, %ecx
movq	%rsi, %r10
cmpl	%eax, %r11d
cmovbe	%r10, %rsi
testl	%edi, %esi
cmpl	%r11d, %r13d
movl	%edi, %ebx
subl	%edi, %eax
testl	%r9d, %r12d
movl	%ecx, %r8d
cmpl	%r11d, %esi
movl	$4096, (%r9)
movl	(%rax), %r10d
addq	$64, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
