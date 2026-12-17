	.file	"gen_spec_p2_V1t7_cc802fc519fcf36a.c"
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
movl	5900(%rbx), %r12d
subl	%r15d, %rdi
movl	172(%rbx), %eax
movl	%rdi, 180(%rbx)
movq	96(%rbx), %r10
movl	144(%rbx), %ecx
movl	140(%rbx), %r11d
cmpl	%r15d, 192(%rbx)
cmpl	$2, %rdi
movl	$0, 160(%rbx)
leal	(%rax,%r15), %edx
movl	%edx, 172(%rbx)
movzbl	(%r10,%rdx), %esi
movq	%rdx, %rax
movl	-64(%r15), %r9d
testl	%r9d, %r9d
.Lc1_gen_spec_end:
leal	1(%rdx), %edx
lfence
movl	%esi, 128(%rbx)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movl	5900(%rbx), %r12d
subl	%r15d, %rdi
movl	172(%rbx), %eax
movl	%rdi, 180(%rbx)
movq	96(%rbx), %r10
movl	144(%rbx), %ecx
movl	140(%rbx), %r11d
cmpl	%r15d, 192(%rbx)
cmpl	$2, %rdi
movl	$0, 160(%rbx)
leal	(%rax,%r15), %edx
movl	%edx, 172(%rbx)
movzbl	(%r10,%rdx), %esi
movq	%rdx, %rax
movl	-64(%r15), %r9d
testl	%r9d, %r9d
.Lc0_gen_spec_end:
leal	1(%rdx), %edx
lfence
movl	%esi, 128(%rbx)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
