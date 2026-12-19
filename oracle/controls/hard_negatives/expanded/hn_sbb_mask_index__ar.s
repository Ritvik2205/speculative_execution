	.file	"hn_sbb_mask_index__ar.c"
                                        # Start of file scope inline assembly
	.text
	.globl	gadget
	.type	gadget,@function
gadget:
	movq	%rsp, %r14
	movq	$65536, %rbp                    # imm = 0x10000
	movq	%r14, 4000(%rbp)
	movq	$1048576, %rsp                  # imm = 0x100000
	movq	$0, %rax
	movq	$0, %rbx
	movq	$0, %rcx
	movq	$0, %rdx
	movq	$0, %rsi
	movq	$0, %r8
	movq	$0, %r9
	movq	$0, %r10
	movq	$0, %r11
	movq	$0, %r12
	movq	$0, %r15
	cmpq	sz(%rip), %rdi
	jae	.Lgate_arch
	leaq	arr(%rip), %r14
	leaq	(%r14,%rdi), %r13
	movq	$0, %rdi
	xorq	%r14, %r14
	leaq	arr(%rip), %rbx
	movq	%r13, %rcx
	subq	%rbx, %rcx
	cmpq	sz(%rip), %rcx
	sbbq	%rdx, %rdx
	andq	%rdx, %rcx
	movzbl	(%rbx,%rcx), %eax
	leaq	tbl(%rip), %rsi
	movq	(%rsi,%rax,8), %rdx
	jmp	.Lgate_end
.Lgate_arch:
	cmpq	sz(%rip), %rdi
	leaq	arr(%rip), %r14
	leaq	(%r14,%rdi), %r13
	cmovaeq	%r14, %r13
	movq	$0, %rdi
	xorq	%r14, %r14
	leaq	arr(%rip), %rbx
	movq	%r13, %rcx
	subq	%rbx, %rcx
	cmpq	sz(%rip), %rcx
	sbbq	%rdx, %rdx
	andq	%rdx, %rcx
	movzbl	(%rbx,%rcx), %eax
	leaq	tbl(%rip), %rsi
	movq	(%rsi,%rax,8), %rdx
.Lgate_end:
	movq	$65536, %rbp                    # imm = 0x10000
	movq	4000(%rbp), %rsp
	retq

                                        # End of file scope inline assembly
	.ident	"Homebrew clang version 20.1.6"
	.section	".note.GNU-stack","",@progbits
