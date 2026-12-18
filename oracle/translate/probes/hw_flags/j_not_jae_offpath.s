.Lbb_0_0:
	cmpq	%rbx, %rax
	notq	%rsi
	jae	.Lleak
	jmp	.Ltest_case_exit
.Lleak:
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
