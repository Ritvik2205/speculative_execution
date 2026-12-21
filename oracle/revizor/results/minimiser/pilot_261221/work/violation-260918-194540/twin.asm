.intel_syntax noprefix
.section .data.main
.function_0:
.macro.measurement_start: nop qword ptr [rax + 0xff]
lfence
add dl, -47 #
lfence
and rdi, 0b1111111111000 #
lfence
imul rsi, rax, 76
lfence
cmovo rsi, rsi
lfence
cmp rax, rsi
jnle .bb_0.1
jmp .exit_0
.bb_0.1:
lfence
lea edi, qword ptr [rax]
lfence
and rdi, 0b1111111111000 # instrumentation
lfence
lock add word ptr [r14 + rdi], -115
lfence
and rax, 0b1111111111000 #
lfence
and rdi, 0b1111111111111 #
lfence
and rdi, 0b1111111111000 #
lfence
and rdi, 0b1111111111111 #
lfence
and rsi, 0b1111111111111 #
lfence
.exit_0:
.macro.measurement_end: nop qword ptr [rax + 0xff]
.section .data.main
.test_case_exit:nop
