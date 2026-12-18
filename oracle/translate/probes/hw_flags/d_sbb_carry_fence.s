.Lbb_0_0:
	cmpq	%rbx, %rax
	sbbq	%rcx, %rcx
	andq	$64, %rcx
	cmpq	%rbx, %rdx
	jb	.Ltest_case_exit
	lfence
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
