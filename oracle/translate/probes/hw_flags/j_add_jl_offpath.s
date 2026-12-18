.Lbb_0_0:
	addq	%rbx, %rax
	jl	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
