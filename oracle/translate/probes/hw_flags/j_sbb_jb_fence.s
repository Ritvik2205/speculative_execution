.Lbb_0_0:
	cmpq	%rsi, %rdi
	sbbq	%rbx, %rax
	jb	.Ltest_case_exit
	lfence
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
