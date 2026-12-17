	.file	"gen_spec_p2_V1t7_47135a5428848351.c"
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
negl	%r10d
movq	-8(%rsp), %rdx
cmpl	$6, (%r15)
.Lc1_gen_spec_end:
addl	$1, %r9d
movl	%r9d, -2072(%rbp)
lfence
cltq
movq	-8(%rcx), %r9
movl	-40(%rcx), %ebx
movl	-56(%rcx), %edi
xorl	%ecx, %ecx
movq	%r9, -32(%rsp)
movw	%cx, -168(%r9,%r15)
leaq	fn_target, %rcx
cmpl	$4096, %esi
movq	-2208(%rbp), %r9
movslq	%esi, %rcx
xorl	%eax, %r11d
movl	$0, (%rsp)
movq	-2184(%rbp), %r11
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
negl	%r10d
movq	-8(%rsp), %rdx
cmpl	$6, (%r15)
.Lc0_gen_spec_end:
addl	$1, %r9d
movl	%r9d, -2072(%rbp)
lfence
cltq
movq	-8(%rcx), %r9
movl	-40(%rcx), %ebx
movl	-56(%rcx), %edi
xorl	%ecx, %ecx
movq	%r9, -32(%rsp)
movw	%cx, -168(%r9,%r15)
leaq	fn_target, %rcx
cmpl	$4096, %esi
movq	-2208(%rbp), %r9
movslq	%esi, %rcx
xorl	%eax, %r11d
movl	$0, (%rsp)
movq	-2184(%rbp), %r11
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
