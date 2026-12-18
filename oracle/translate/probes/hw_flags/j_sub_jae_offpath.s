.Lbb_0_0:
	subq	%rbx, %rax
	jae	.Lleak
	jmp	.Ltest_case_exit
.Lleak:
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
