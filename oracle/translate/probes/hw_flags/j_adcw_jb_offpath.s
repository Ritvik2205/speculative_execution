.Lbb_0_0:
	cmpq	%rsi, %rdi
	adcw	%bx, 64(%r14)
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
