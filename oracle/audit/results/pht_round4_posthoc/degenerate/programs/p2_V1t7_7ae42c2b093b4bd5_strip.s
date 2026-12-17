	.file	"gen_spec_p2_V1t7_7ae42c2b093b4bd5.c"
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
movzwl	%cx, %ecx
orl	%r12d, %ecx
orl	%ebp, %ecx
movzbl	3(%rdx), %r13d
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc1_gen_spec_end:
testb	$8, %al
sall	$18, %ecx
andl	$63, %r13d
andl	$1835008, %ecx
lfence
sall	$6, %r12d
orl	%r13d, %ecx
andl	$4032, %r12d
orl	%ebp, %ecx
orl	%r12d, %ecx
movq	%rdi, (%r15)
xorl	%eax, %eax
movzbl	4(%rdx), %rbx
testb	$4, %al
sall	$24, %ecx
andl	$63, %rbx
andl	$50331648, %ecx
sall	$12, %r12d
orl	%rbx, %ecx
andl	$258048, %r12d
sall	$6, %r13d
orl	%ebp, %ecx
andl	$4032, %r13d
orl	%r12d, %ecx
orl	%r13d, %ecx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	%cx, %ecx
orl	%r12d, %ecx
orl	%ebp, %ecx
movzbl	3(%rdx), %r13d
movzwl	-16(%r15), %edx
testl	%edx, %edx
.Lc0_gen_spec_end:
testb	$8, %al
sall	$18, %ecx
andl	$63, %r13d
andl	$1835008, %ecx
lfence
sall	$6, %r12d
orl	%r13d, %ecx
andl	$4032, %r12d
orl	%ebp, %ecx
orl	%r12d, %ecx
movq	%rdi, (%r15)
xorl	%eax, %eax
movzbl	4(%rdx), %rbx
testb	$4, %al
sall	$24, %ecx
andl	$63, %rbx
andl	$50331648, %ecx
sall	$12, %r12d
orl	%rbx, %ecx
andl	$258048, %r12d
sall	$6, %r13d
orl	%ebp, %ecx
andl	$4032, %r13d
orl	%r12d, %ecx
orl	%r13d, %ecx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
