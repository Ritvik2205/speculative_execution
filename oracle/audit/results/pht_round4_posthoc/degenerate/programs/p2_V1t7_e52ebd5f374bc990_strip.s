	.file	"gen_spec_p2_V1t7_e52ebd5f374bc990.c"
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
movq %r15, default_pat_context-2032(%rbp)
testq	%rcx, %rcx
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc1_gen_spec_end:
testq	%r9, %r9
subl	$6, %edx
cmpw	$1, %dx
cmpl	$2, %edi
movq	%r9, %rcx
movl	%r8d, %ecx
leaq	.Lc1_C-1977(%rbp), %rdx
movl	$1, %esi
xorl	%eax, %eax
xorl	%eax, %eax
lfence
cmpl	$4, %edi
cmpl	$3, %edi
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	dat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	dat_context-2016(%rbp), %rcx
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	default_pat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	default_pat_context-2016(%rbp), %rcx
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	default_dat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	default_dat_context-2016(%rbp), %rcx
movq	dat_context-2040(%rbp), %rcx
movq	(%rax), %rcx
movq	outfile(%rip), %rdi
leaq	.Lc1_C-1979(%rbp), %rdx
xorl	%eax, %eax
movl	$1, %esi
jmp .Lgate_end
.Lgate_arch:
cmpq sz(%rip), %rdi
leaq arr(%rip), %r14
leaq (%r14,%rdi), %r15
cmovae %r14, %r15
movq $0, %rdi
xorq %r14, %r14
movq %r15, default_pat_context-2032(%rbp)
testq	%rcx, %rcx
movq	%r15, -2056(%rbp)
movq	-2056(%rbp), %r11
movq	%r11, %r9
cmpq	$1, (%r9,%rbx)
.Lc0_gen_spec_end:
testq	%r9, %r9
subl	$6, %edx
cmpw	$1, %dx
cmpl	$2, %edi
movq	%r9, %rcx
movl	%r8d, %ecx
leaq	.Lc0_C-1977(%rbp), %rdx
movl	$1, %esi
xorl	%eax, %eax
xorl	%eax, %eax
lfence
cmpl	$4, %edi
cmpl	$3, %edi
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	dat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	dat_context-2016(%rbp), %rcx
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	default_pat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	default_pat_context-2016(%rbp), %rcx
movl	test_mode(%rip), %edx
cmpl	$8, %edx
movq	default_dat_context-2032(%rbp), %rcx
cmpl	$16, %edx
cmovne	default_dat_context-2016(%rbp), %rcx
movq	dat_context-2040(%rbp), %rcx
movq	(%rax), %rcx
movq	outfile(%rip), %rdi
leaq	.Lc0_C-1979(%rbp), %rdx
xorl	%eax, %eax
movl	$1, %esi
.Lgate_end:
movq $65536, %rbp
movq 4000(%rbp), %rsp
ret

	.ident	"GCC: (Ubuntu 13.3.0-6ubuntu2~24.04.1) 13.3.0"
	.section	.note.GNU-stack,"",@progbits
