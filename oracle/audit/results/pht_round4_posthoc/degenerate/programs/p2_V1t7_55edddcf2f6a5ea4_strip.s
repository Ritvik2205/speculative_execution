	.file	"gen_spec_p2_V1t7_55edddcf2f6a5ea4.c"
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
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc1_gen_spec_end:
lfence
movzbl	-16(%r11), %r11d
andl	$1, %r11d
xorl	$1, %r11d
movq	-2072(%rbp), %r12
leaq	-2080(%rbp), %rdx
xorl	%r11d, %r11d
leaq	-2088(%rbp), %r9
leaq	-2096(%rbp), %r10
movl	$1, %eax
movq	-2056(%rbp), %r11
movzbl	-56(%r11), %r11d
shrb	$5, %r11b
andl	$1, %r11d
xorl	$1, %r11d
movq	%r10, %r8
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -2056(%rbp)
movzbl	-40(%r15), %ecx
cmpb	%cl, -40(%r13)
.Lc0_gen_spec_end:
lfence
movzbl	-16(%r11), %r11d
andl	$1, %r11d
xorl	$1, %r11d
movq	-2072(%rbp), %r12
leaq	-2080(%rbp), %rdx
xorl	%r11d, %r11d
leaq	-2088(%rbp), %r9
leaq	-2096(%rbp), %r10
movl	$1, %eax
movq	-2056(%rbp), %r11
movzbl	-56(%r11), %r11d
shrb	$5, %r11b
andl	$1, %r11d
xorl	$1, %r11d
movq	%r10, %r8
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
