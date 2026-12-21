.intel_syntax noprefix
.section .data.main
.function_0:
.macro.measurement_start: nop qword ptr [rax + 0xff]
lfence
lfence
add cl, 75 #
lfence
xchg dl, cl
lfence
and rdi, 0b1111111111111 #
lfence
and rdi, 0b1111111111111 # instrumentation
lfence
neg qword ptr [r14 + rdi]
jns .bb_0.1
jmp .exit_0
.bb_0.1:
lfence
add dl, 63 #
lfence
and rdx, 0b1111111111111 # instrumentation
lfence
and rax, qword ptr [r14 + rdx]
lfence
and rax, 0b1111111111000 # instrumentation
lfence
lock sub byte ptr [r14 + rax], -4
lfence
and rbx, 0b1111111111111 #
lfence
and rbx, 0b1111111111111 #
lfence
and rbx, 0b1111111111000 #
.exit_0:
.macro.measurement_end: nop qword ptr [rax + 0xff]
.section .data.main
.test_case_exit:nop
