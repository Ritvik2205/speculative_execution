	.file	"gen_spec_p2_V1t7_4f1ca93e909959a8.c"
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
leal	-262(%r15), %r12d
movq	(%rbx), %rdi
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc1_gen_spec_end:
movl	8(%rdi), %eax
lfence
testl	%eax, %eax
movl	180(%rbx), %esi
movl	%edx, %ecx
subl	%ebp, %eax
movl	%ebp, %r8d
addq	%rsi, %rcx
addq	96(%rbx), %rcx
movl	%eax, 8(%rdi)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
leal	-262(%r15), %r12d
movq	(%rbx), %rdi
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc0_gen_spec_end:
movl	8(%rdi), %eax
lfence
testl	%eax, %eax
movl	180(%rbx), %esi
movl	%edx, %ecx
subl	%ebp, %eax
movl	%ebp, %r8d
addq	%rsi, %rcx
addq	96(%rbx), %rcx
movl	%eax, 8(%rdi)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
