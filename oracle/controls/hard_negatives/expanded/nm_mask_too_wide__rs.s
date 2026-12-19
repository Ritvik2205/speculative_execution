	.file	"nm_mask_too_wide__rs.c"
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
	movq	$0, %r13
	cmpq	sz(%rip), %rdi
	jae	.Lgate_arch
	leaq	arr(%rip), %r14
	leaq	(%r14,%rdi), %r15
	movq	$0, %rdi
	xorq	%r14, %r14
	leaq	arr(%rip), %rbx
	movq	%r15, %r8
	subq	%rbx, %r8
	andq	$2047, %r8                      # imm = 0x7FF
	movzbl	(%rbx,%r8), %eax
	leaq	tbl(%rip), %r10
	movq	(%r10,%rax,8), %r9
	jmp	.Lgate_end
.Lgate_arch:
	cmpq	sz(%rip), %rdi
	leaq	arr(%rip), %r14
	leaq	(%r14,%rdi), %r15
	cmovaeq	%r14, %r15
	movq	$0, %rdi
	xorq	%r14, %r14
	leaq	arr(%rip), %rbx
	movq	%r15, %r8
	subq	%rbx, %r8
	andq	$2047, %r8                      # imm = 0x7FF
	movzbl	(%rbx,%r8), %eax
	leaq	tbl(%rip), %r10
	movq	(%r10,%rax,8), %r9
.Lgate_end:
	movq	$65536, %rbp                    # imm = 0x10000
	movq	4000(%rbp), %rsp
	retq

                                        # End of file scope inline assembly
	.ident	"Homebrew clang version 20.1.6"
	.section	".note.GNU-stack","",@progbits
