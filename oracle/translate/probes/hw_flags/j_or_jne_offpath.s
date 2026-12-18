.Lbb_0_0:
	cmpq	%rbx, %rbx
	orq	%rsi, %rax
	jne	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
