.intel_syntax noprefix
.section .data.main
.function_0:
.macro.measurement_start: nop qword ptr [rax + 0xff]
lfence
and ax, -21522
lfence
and rax, 0b1111111111111 #
lfence
and rsi, 0b1111111111111 #
lfence
and rdx, 0b1111111111111 # instrumentation
lfence
add word ptr [r14 + rdx], cx
lfence
and rbx, 0b1111111111111 # instrumentation
lfence
or word ptr [r14 + rbx], 0b1000 # instrumentation
lfence
and byte ptr [r14 + rbx], 0b11111000 # instrumentation
lfence
and dx, 0b11 #
lfence
and rsi, 0b1111111111111 # instrumentation
lfence
sub cl, byte ptr [r14 + rsi]
jnle .bb_0.1
jmp .exit_0
.bb_0.1:
lfence
add al, 51 # instrumentation
lfence
and rdx, 0b1111111111111 #
lfence
and rax, 0b1111111111111 #
lfence
and rdi, 0b1111111111000 # instrumentation
lfence
lock or byte ptr [r14 + rdi], dl
.exit_0:
.macro.measurement_end: nop qword ptr [rax + 0xff]
.section .data.main
.test_case_exit:nop
