.Lbb_0_0:
	cmpq	%rbx, %rbx
	andq	%rsi, %rax
	jnp	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
