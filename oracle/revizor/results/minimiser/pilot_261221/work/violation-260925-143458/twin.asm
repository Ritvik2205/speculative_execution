.intel_syntax noprefix
.section .data.main
.function_0:
.macro.measurement_start: nop qword ptr [rax + 0xff]
lfence
add dl, 40 # instrumentation
lfence
lea dx, qword ptr [rsi + rsi]
lfence
and rcx, 0b1111111111111 #
lfence
and rdi, 0b1111111111111 # instrumentation
lfence
and rdx, 0b111 # instrumentation
lfence
btc qword ptr [r14 + rdi], rdx
jbe .bb_0.1
jmp .exit_0
.bb_0.1:
lfence
and rsi, 0b1111111111111 #
lfence
and rax, 0b1111111111000 #
lfence
and rbx, 0b1111111111111 # instrumentation
lfence
dec byte ptr [r14 + rbx]
lfence
and rcx, 0b1111111111111 #
lfence
and rdi, 0b1111111111111 #
lfence
and rdi, 0b1111111111111 #
.exit_0:
.macro.measurement_end: nop qword ptr [rax + 0xff]
.section .data.main
.test_case_exit:nop
