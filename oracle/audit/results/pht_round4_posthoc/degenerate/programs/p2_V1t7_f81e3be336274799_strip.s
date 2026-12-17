	.file	"gen_spec_p2_V1t7_f81e3be336274799.c"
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
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
lfence
movq	%r15, -2056(%rbp)
movzbl	-16(%rbx), %ebx
andl	$1, %ebx
xorl	$1, %ebx
movq	-2072(%rbp), %rcx
leaq	-2080(%rbp), %rax
xorl	%ebx, %ebx
leaq	-2056(%rbp), %r9
leaq	-2088(%rbp), %r8
movl	$1, %r11d
movq	-2096(%rbp), %rbx
movzbl	-56(%rbx), %ebx
shrb	$5, %bl
andl	$1, %ebx
xorl	$1, %ebx
movq	%r8, %r13
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
lfence
movq	%r15, -2056(%rbp)
movzbl	-16(%rbx), %ebx
andl	$1, %ebx
xorl	$1, %ebx
movq	-2072(%rbp), %rcx
leaq	-2080(%rbp), %rax
xorl	%ebx, %ebx
leaq	-2056(%rbp), %r9
leaq	-2088(%rbp), %r8
movl	$1, %r11d
movq	-2096(%rbp), %rbx
movzbl	-56(%rbx), %ebx
shrb	$5, %bl
andl	$1, %ebx
xorl	$1, %ebx
movq	%r8, %r13
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
