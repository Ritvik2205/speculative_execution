	.file	"gen_spec_p2_V1t7_5832e1cd2432be48.c"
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
movzwl	%r8w, %r8d
orl	%esi, %r8d
movzbl	-8(%r10), %ecx
testb	$8, %al
sall	$18, %r8d
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc1_gen_spec_end:
lfence
andl	$63, %ecx
andl	$256, %r8d
sall	$6, %esi
orl	%ecx, %r8d
andl	$0xff, %esi
orl	%esi, %r8d
movq	%rdx, (%r15)
xorl	%eax, %eax
movzbl	-16(%r10), %r12d
testb	$4, %al
sall	$24, %r8d
andl	$63, %r8d
andl	$256, %r8d
sall	$12, %esi
orl	%eax, %r8d
andl	$256, %esi
sall	$6, %ecx
andl	$4096, %ecx
orl	%esi, %r8d
orl	%ecx, %r8d
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movzwl	%r8w, %r8d
orl	%esi, %r8d
movzbl	-8(%r10), %ecx
testb	$8, %al
sall	$18, %r8d
movq	-16(%r15), %r11
testq	%r11, %r11
.Lc0_gen_spec_end:
lfence
andl	$63, %ecx
andl	$256, %r8d
sall	$6, %esi
orl	%ecx, %r8d
andl	$0xff, %esi
orl	%esi, %r8d
movq	%rdx, (%r15)
xorl	%eax, %eax
movzbl	-16(%r10), %r12d
testb	$4, %al
sall	$24, %r8d
andl	$63, %r8d
andl	$256, %r8d
sall	$12, %esi
orl	%eax, %r8d
andl	$256, %esi
sall	$6, %ecx
andl	$4096, %ecx
orl	%esi, %r8d
orl	%ecx, %r8d
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
