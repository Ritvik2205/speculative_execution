.Lbb_0_0:
	andq	$0, %rax
	jne	.Ltest_case_exit
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
