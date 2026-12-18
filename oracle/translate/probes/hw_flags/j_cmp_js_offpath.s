.Lbb_0_0:
	cmpq	%rbx, %rax
	js	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
