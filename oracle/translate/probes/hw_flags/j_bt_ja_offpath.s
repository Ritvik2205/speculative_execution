.Lbb_0_0:
	cmpq	%rbx, %rax
	btq	$3, %rsi
	ja	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
