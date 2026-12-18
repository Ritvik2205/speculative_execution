.Lbb_0_0:
	cmpq	%rbx, %rax
	movq	$0, %rcx
	adcq	$0, %rcx
	shlq	$6, %rcx
	cmpq	%rbx, %rdx
	jb	.Ltest_case_exit
	lfence
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
