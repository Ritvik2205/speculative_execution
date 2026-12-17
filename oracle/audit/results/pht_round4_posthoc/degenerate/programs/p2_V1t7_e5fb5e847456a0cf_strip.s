	.file	"gen_spec_p2_V1t7_e5fb5e847456a0cf.c"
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
leaq	fn_target, %rcx
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc1_gen_spec_end:
lfence
movq	$4096, (%rdx)
movq	%r10, (%r11)
leaq	fn_target, %rdi
movq	%r9, (%rbx)
movq	$8, (%r10)
movq	$32, (%r8)
testq	%rbx, %rcx
movq	%r11, (%r9)
movq	%rdi, %rcx
addq	$4096, %rdx
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
leaq	fn_target, %rcx
movq	-16(%r15), %rcx
cmpq	$65535, %rcx
.Lc0_gen_spec_end:
lfence
movq	$4096, (%rdx)
movq	%r10, (%r11)
leaq	fn_target, %rdi
movq	%r9, (%rbx)
movq	$8, (%r10)
movq	$32, (%r8)
testq	%rbx, %rcx
movq	%r11, (%r9)
movq	%rdi, %rcx
addq	$4096, %rdx
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
