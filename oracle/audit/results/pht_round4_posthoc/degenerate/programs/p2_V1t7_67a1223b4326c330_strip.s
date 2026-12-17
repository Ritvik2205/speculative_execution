	.file	"gen_spec_p2_V1t7_67a1223b4326c330.c"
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
movl	$4096, %ecx
movq	%rsi, %rax
testq	%r13, %rsi
xorl	%r13d, %ebx
movq	%rdi, %r13
movl	%r8d, %eax
movb	$4096, (%rdx)
movl	$64, %esi
movl	$0xff, %r10d
movq	%r12, %rbx
testq	%rcx, %r10
movb	$256, (%r11)
addq	$1, %r8
xorl	%esi, %r13d
movl	%r11d, %ecx
movq	%rdi, %rcx
xorl	%r8d, %edx
testl	%r11d, %r10d
xorl	%edx, %eax
xorl	%r12d, %r10d
movl	%edx, %r10d
movl	$32, %r12d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
movq	%r9, %r12
testq	%r11, %rdi
lfence
movb	$0xff, (%rdi)
movl	(%rbx), %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	$4096, %ecx
movq	%rsi, %rax
testq	%r13, %rsi
xorl	%r13d, %ebx
movq	%rdi, %r13
movl	%r8d, %eax
movb	$4096, (%rdx)
movl	$64, %esi
movl	$0xff, %r10d
movq	%r12, %rbx
testq	%rcx, %r10
movb	$256, (%r11)
addq	$1, %r8
xorl	%esi, %r13d
movl	%r11d, %ecx
movq	%rdi, %rcx
xorl	%r8d, %edx
testl	%r11d, %r10d
xorl	%edx, %eax
xorl	%r12d, %r10d
movl	%edx, %r10d
movl	$32, %r12d
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
movq	%r9, %r12
testq	%r11, %rdi
lfence
movb	$0xff, (%rdi)
movl	(%rbx), %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
