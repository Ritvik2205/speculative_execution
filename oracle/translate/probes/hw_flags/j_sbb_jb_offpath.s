.Lbb_0_0:
	cmpq	%rsi, %rdi
	sbbq	%rbx, %rax
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
