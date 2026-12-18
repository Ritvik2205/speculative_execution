.Lbb_0_0:
	cmpq	%rbx, %rbx
	movq	$0, %rcx
	andq	%rsi, %rax
	cmovneq	%rdi, %rcx
	cmpq	%rbx, %rdx
	jb	.Ltest_case_exit
	movq	(%r14), %rdx
.Ltest_case_exit:
	nop
