	.file	"gen_spec_p2_V1t7_1ba3ea5e3271b578.c"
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
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc1_gen_spec_end:
movq %r15, 1(%rbp)
lfence
movq	%rdi, %rcx
movzbl	(%rdi), %ebx
testb	%bl, %bl
movq	%rax, %r13
movq	0(%r13), %rax
movzbl	%bl, %r12d
testb	$1, 1(%rax,%r12,2)
movq	(%rax), %rax
movzbl	(%rax,%r12,4), %ebx
movb	%bl, 0(%rbp)
movzbl	1(%rbp), %ebx
testb	%bl, %bl
movq	%rcx, %rax
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	-32(%r15), %rdi
cmpl	$1, %edi
.Lc0_gen_spec_end:
movq %r15, 1(%rbp)
lfence
movq	%rdi, %rcx
movzbl	(%rdi), %ebx
testb	%bl, %bl
movq	%rax, %r13
movq	0(%r13), %rax
movzbl	%bl, %r12d
testb	$1, 1(%rax,%r12,2)
movq	(%rax), %rax
movzbl	(%rax,%r12,4), %ebx
movb	%bl, 0(%rbp)
movzbl	1(%rbp), %ebx
testb	%bl, %bl
movq	%rcx, %rax
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
