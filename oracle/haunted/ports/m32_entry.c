/* Linked into every -m32 build of oracle/haunted/run_m32.py, compiled with -DVICTIM=<function>. Ours.
 *
 * Haunted starts at -entrypoint and ends a path at the last byte of that function. Two things in
 * the pinned source (2508b22) break on compiled code that is not shaped like the authors' -O0 benchmarks:
 *   - a `ret` pops Haunted's shadow stack (relse.ml do_return); the entry function was never called,
 *     so an early return or a tail call in it dies with Not_found;
 *   - every executed `ret` looks up the symbol `main` (relse_stubs.ml is_ret_from_main); without one
 *     it dies with "Assertion failed" (base/utils.ml:27).
 * So Haunted enters at haunted_entry, which calls the victim the way a C caller does (cdecl: the
 * arguments are already on the stack, at the entry esp and esp+4) and ends at its own `ret`, the last
 * byte of haunted_entry, where Haunted stops. `main` exists only for the lookup and is never reached.
 */
#define STR_(x) #x
#define STR(x) STR_(x)

__asm__(".text\n"
        ".globl haunted_entry\n"
        ".type haunted_entry, @function\n"
        "haunted_entry:\n"
        "    call " STR(VICTIM) "\n"
        "    ret\n"
        ".size haunted_entry, .-haunted_entry\n"
        ".globl main\n"
        ".type main, @function\n"
        "main:\n"
        "    ret\n"
        ".size main, .-main\n");
