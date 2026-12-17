	.file	"gen_spec_p2_V1t7_558321e7cc700d54.c"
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
movq	%r12, %rax
subq	$32, %rbx
subq	(%rax), %r13
cmpl	$0, -64(%r15)
.Lc1_gen_spec_end:
movq	(%rsi), %rcx
movq	%rcx, %r11
addq	$64, %rbx
cmpq	$0xff, %rax
movq	(%r13), %rdi
subl	$64, (%rdi)
testq	%r11, %rbx
movq	(%rbx), %r8
addq	%rdx, %rdi
movq	$16, (%rdi)
movq	(%r12), %r9
movq	$16, (%r10)
cmpq	%r10, (%rbx)
lfence
cmpq	%rbx, %r8
movq	(%r9), %r8
movq	(%r8), %r11
movq	%r9, (%r11)
movq	%r8, (%r11)
xorl	%ecx, %r13d
addq	$0xff, %rcx
movq	(%rcx), %rax
movq	$8, (%r12)
movq	%r11, (%rbx)
cmpq	%r12, %rbx
movq	(%r10), %rsi
movq	$4096, (%rdi)
movq	%r12, (%r9)
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq	%r12, %rax
subq	$32, %rbx
subq	(%rax), %r13
cmpl	$0, -64(%r15)
.Lc0_gen_spec_end:
movq	(%rsi), %rcx
movq	%rcx, %r11
addq	$64, %rbx
cmpq	$0xff, %rax
movq	(%r13), %rdi
subl	$64, (%rdi)
testq	%r11, %rbx
movq	(%rbx), %r8
addq	%rdx, %rdi
movq	$16, (%rdi)
movq	(%r12), %r9
movq	$16, (%r10)
cmpq	%r10, (%rbx)
lfence
cmpq	%rbx, %r8
movq	(%r9), %r8
movq	(%r8), %r11
movq	%r9, (%r11)
movq	%r8, (%r11)
xorl	%ecx, %r13d
addq	$0xff, %rcx
movq	(%rcx), %rax
movq	$8, (%r12)
movq	%r11, (%rbx)
cmpq	%r12, %rbx
movq	(%r10), %rsi
movq	$4096, (%rdi)
movq	%r12, (%r9)
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
