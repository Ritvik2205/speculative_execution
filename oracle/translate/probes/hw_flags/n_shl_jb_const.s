.Lbb_0_0:
	andq	$1, %rax
	shlq	$3, %rax
	jb	.Ltest_case_exit
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
