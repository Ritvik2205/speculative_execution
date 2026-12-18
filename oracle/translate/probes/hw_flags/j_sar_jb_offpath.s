.Lbb_0_0:
	sarl	$5, %eax
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
