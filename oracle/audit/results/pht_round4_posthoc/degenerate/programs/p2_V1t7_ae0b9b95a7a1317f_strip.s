	.file	"gen_spec_p2_V1t7_ae0b9b95a7a1317f.c"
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
andl	$8, %r12d
cmpl	%edi, %ecx
cmpl	$0xff, %r9d
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
lfence
cmpb	%dl, %r10b
cmpl	$8, %eax
cmpl	$64, %esi
movabsq	$4096, %r10
xorl	%eax, %r13d
movabsq	$16, %rbx
xorl	%r9d, %esi
cmpl	$16, %r12d
cmovb	%r10, %rdi
andl	$16, %r11d
cmpl	$1, %r12d
addl	%r8d, %r10d
movl	%edi, %r10d
addq	%r12, %rcx
andl	$16, %edi
cmpl	$1, %esi
testl	%r12d, %r11d
andl	$32, %esi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
andl	$8, %r12d
cmpl	%edi, %ecx
cmpl	$0xff, %r9d
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
lfence
cmpb	%dl, %r10b
cmpl	$8, %eax
cmpl	$64, %esi
movabsq	$4096, %r10
xorl	%eax, %r13d
movabsq	$16, %rbx
xorl	%r9d, %esi
cmpl	$16, %r12d
cmovb	%r10, %rdi
andl	$16, %r11d
cmpl	$1, %r12d
addl	%r8d, %r10d
movl	%edi, %r10d
addq	%r12, %rcx
andl	$16, %edi
cmpl	$1, %esi
testl	%r12d, %r11d
andl	$32, %esi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
