.Lbb_0_0:
	cmpq	%rbx, %rbx
	movq	$0, %rcx
	andq	%rsi, %rax
	cmovneq	%rdi, %rcx
	cmpq	%rbx, %rdx
	jb	.Ltest_case_exit
	lfence
	movq	(%r14,%rcx), %rdx
.Ltest_case_exit:
	nop
