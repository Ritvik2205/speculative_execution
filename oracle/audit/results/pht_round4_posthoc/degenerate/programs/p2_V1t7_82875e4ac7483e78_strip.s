	.file	"gen_spec_p2_V1t7_82875e4ac7483e78.c"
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
movq	%r15, -8(%rsp)
movl	$1, %r13d
movq	%rsp, %r8
movl	$21, %r11d
movq	%rbp, %r8
movq	%rbp, %r11
movq	%r10, %r8
movl	%edi, %r13d
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
movq	-8(%rsp), %r13
lfence
movl	$21, %eax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, -8(%rsp)
movl	$1, %r13d
movq	%rsp, %r8
movl	$21, %r11d
movq	%rbp, %r8
movq	%rbp, %r11
movq	%r10, %r8
movl	%edi, %r13d
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
movq	-8(%rsp), %r13
lfence
movl	$21, %eax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
