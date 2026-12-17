	.file	"gen_spec_p2_V1t7_b93a2a6b6983c384.c"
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
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc1_gen_spec_end:
movl	-8(%r12), %r13d
movq	$0, -16(%r12)
movl	$0, -24(%r12)
lfence
movq	$0, -32(%r12)
movq	$0, -32(%r15)
movq	$0, -8(%r15)
movq	$0, -40(%r15)
testl	%r13d, %r13d
andl	$1, %r13d
movq	%r13, -48(%r15)
movq	-2104(%rbp), %r13
movq	$64, -64(%r12)
movl	$32768, -208(%r12)
movq	%r13, -176(%r12)
leaq	-160(%r12), %r13
movq	%r13, -160(%r12)
movq	%r13, %r11
movq	-2200(%rbp), %r13
movq	$0, -40(%r12)
movq	%r13, -192(%r12)
xorl	%r13d, %r13d
movq	$0, -192(%r12)
movl	$0, -216(%r12)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r15, %rcx
movzwl	(%rcx), %edi
cmpw	%r11w, %di
.Lc0_gen_spec_end:
movl	-8(%r12), %r13d
movq	$0, -16(%r12)
movl	$0, -24(%r12)
lfence
movq	$0, -32(%r12)
movq	$0, -32(%r15)
movq	$0, -8(%r15)
movq	$0, -40(%r15)
testl	%r13d, %r13d
andl	$1, %r13d
movq	%r13, -48(%r15)
movq	-2104(%rbp), %r13
movq	$64, -64(%r12)
movl	$32768, -208(%r12)
movq	%r13, -176(%r12)
leaq	-160(%r12), %r13
movq	%r13, -160(%r12)
movq	%r13, %r11
movq	-2200(%rbp), %r13
movq	$0, -40(%r12)
movq	%r13, -192(%r12)
xorl	%r13d, %r13d
movq	$0, -192(%r12)
movl	$0, -216(%r12)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
