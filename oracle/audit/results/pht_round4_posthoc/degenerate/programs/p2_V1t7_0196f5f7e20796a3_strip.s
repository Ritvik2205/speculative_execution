	.file	"gen_spec_p2_V1t7_0196f5f7e20796a3.c"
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
movq %r15, stdin(%rip)
xorl	%rsi, %rsi
addq	$1, %rsi
movb	%al, (%r12,%rsi)
cmpl	$10, %eax
cmpq	$8212, %rsi
movq	%rbx, %rdi
cmpl	$-1, %eax
movl	posix_pattern_file(%rip), %eax
testq	%rsi, %rsi
movzbl	16(%rsp), %edx
testl	%eax, %eax
cmpb	$10, %dl
cmpq	%rbx, stdin(%rip)
movq	%rbx, %rdi
movl	$1, %eax
movq	8232(%rsp), %rdx
subq	%fs:40, %rdx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc1_gen_spec_end:
lfence
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, stdin(%rip)
xorl	%rsi, %rsi
addq	$1, %rsi
movb	%al, (%r12,%rsi)
cmpl	$10, %eax
cmpq	$8212, %rsi
movq	%rbx, %rdi
cmpl	$-1, %eax
movl	posix_pattern_file(%rip), %eax
testq	%rsi, %rsi
movzbl	16(%rsp), %edx
testl	%eax, %eax
cmpb	$10, %dl
cmpq	%rbx, stdin(%rip)
movq	%rbx, %rdi
movl	$1, %eax
movq	8232(%rsp), %rdx
subq	%fs:40, %rdx
movq	-16(%r15), %r15
testq	%r15, %r15
.Lc0_gen_spec_end:
lfence
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
