	.file	"gen_spec_p2_V1t7_6463b05853eee978.c"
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
andl	$256, %r11d
orl	%edx, %ebx
orl	%r9d, %ecx
movzbl	(%r12), %ebx
testb	$32, %r13b
sall	$32, %r8d
andl	$4096, %edx
sall	$1, %r8d
andl	$0, %r10d
andl	$16, %r13d
sall	$0xff, %r13d
orl	%eax, %esi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc1_gen_spec_end:
andl	$4096, %r8d
orl	%r9d, %r11d
orl	%r13d, %esi
movq	%rbx, (%rax)
xorl	%ebx, %r8d
movzbl	(%r8), %r13d
testb	$8, %r8b
andl	$16, %r8d
sall	$32, %eax
andl	$8, %r12d
andl	$4096, %r12d
sall	$16, %ecx
lfence
orl	%r8d, %r13d
andl	$8, %r8d
orl	%r10d, %edi
andl	$4096, %r8d
orl	%r11d, %r13d
orl	%ecx, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
andl	$256, %r11d
orl	%edx, %ebx
orl	%r9d, %ecx
movzbl	(%r12), %ebx
testb	$32, %r13b
sall	$32, %r8d
andl	$4096, %edx
sall	$1, %r8d
andl	$0, %r10d
andl	$16, %r13d
sall	$0xff, %r13d
orl	%eax, %esi
movq	%r15, (%rsp)
movq	(%rsp), %r10
movl	(%r10), %r11d
testl	%r11d, %r11d
.Lc0_gen_spec_end:
andl	$4096, %r8d
orl	%r9d, %r11d
orl	%r13d, %esi
movq	%rbx, (%rax)
xorl	%ebx, %r8d
movzbl	(%r8), %r13d
testb	$8, %r8b
andl	$16, %r8d
sall	$32, %eax
andl	$8, %r12d
andl	$4096, %r12d
sall	$16, %ecx
lfence
orl	%r8d, %r13d
andl	$8, %r8d
orl	%r10d, %edi
andl	$4096, %r8d
orl	%r11d, %r13d
orl	%ecx, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
