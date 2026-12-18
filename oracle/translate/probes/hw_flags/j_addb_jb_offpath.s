.Lbb_0_0:
	addb	%bl, %al
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
