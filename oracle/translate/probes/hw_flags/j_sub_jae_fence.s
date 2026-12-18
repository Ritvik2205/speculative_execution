.Lbb_0_0:
	subq	%rbx, %rax
	jae	.Lleak
	jmp	.Ltest_case_exit
.Lleak:
	lfence
	andq	$4032, %rcx
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
