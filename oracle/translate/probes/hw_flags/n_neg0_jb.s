.Lbb_0_0:
	movq	$0, %rax
	cmpq	%rbx, %rbx
	negq	%rax
	jb	.Ltest_case_exit
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
