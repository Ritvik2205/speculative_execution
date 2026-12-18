.Lbb_0_0:
	addq	%rbx, %rax
	jl	.Ltest_case_exit
	lfence
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
