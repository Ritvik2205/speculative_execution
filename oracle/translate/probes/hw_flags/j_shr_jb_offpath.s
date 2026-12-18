.Lbb_0_0:
	shrq	$3, %rax
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
