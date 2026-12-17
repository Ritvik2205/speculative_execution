	.file	"gen_spec_p2_V1t7_3a560154d92c77db.c"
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
andl	%r12d, %ebx
movzwl	-8(%r8), %r12d
andw	$1, %r12w
testb	%bl, %bl
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc1_gen_spec_end:
movq	$0, -16(%rsp)
lfence
movl	%ecx, %r12d
movl	$1, %ebx
shrl	$5, %r12d
sall	%edx, %ebx
orl	%ebx, -24(%rsp,%r12)
cmpl	$5, %r8d
movslq	(%r15,%r8), %r11
addq	%r15, %rax
movl	$1, %r8d
movq	-32(%rsp), %rcx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
andl	%r12d, %ebx
movzwl	-8(%r8), %r12d
andw	$1, %r12w
testb	%bl, %bl
movzbl	(%rdi,%r15), %edi
addq	(%rbp), %rdi
.Lc0_gen_spec_end:
movq	$0, -16(%rsp)
lfence
movl	%ecx, %r12d
movl	$1, %ebx
shrl	$5, %r12d
sall	%edx, %ebx
orl	%ebx, -24(%rsp,%r12)
cmpl	$5, %r8d
movslq	(%r15,%r8), %r11
addq	%r15, %rax
movl	$1, %r8d
movq	-32(%rsp), %rcx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
