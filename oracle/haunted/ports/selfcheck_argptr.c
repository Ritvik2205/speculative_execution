/* Self-check of the memory-file mechanism run_m32.py uses (a pointer argument set on the stack).
 * Ours. Run with the argument pointing at secret (speculation off must be Insecure) and at
 * public_byte (must be Secure). */
#include <stdint.h>

uint8_t array2[256 * 512];
uint8_t secret[16];
uint8_t public_byte;
uint8_t temp;

void victim(uint8_t *p) { temp &= array2[*p << 9]; }
