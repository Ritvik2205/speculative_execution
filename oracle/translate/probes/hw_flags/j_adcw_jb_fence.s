.Lbb_0_0:
	cmpq	%rsi, %rdi
	adcw	%bx, 64(%r14)
	jb	.Ltest_case_exit
	lfence
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
