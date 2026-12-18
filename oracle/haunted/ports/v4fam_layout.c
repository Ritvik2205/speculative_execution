/* Linked with each -m32 build of a gen/v4_family victim (oracle/haunted/run_m32.py). Ours.
 * Mirrors the family's own PoC (gen/v4_family/gen_v4_family.py, as oracle/validators/reference/
 * spectre_v4_full.c): `slot` holds a stale pointer to the secret, the victim is called with
 * &public_byte, stores it into slot and reloads slot.
 *
 *   slot          concrete (from_file): the stale pointer, &secret[0]
 *   secret        16 bytes, the only high symbol
 *   public_byte   low (attacker-visible) contents
 *   argument      first stack argument := &public_byte (the PoC's only call is victim_function_v4(&public_byte))
 */
#include <stdint.h>

uint8_t array2[256 * 512];
uint8_t pad1[64];
uint8_t secret[16];
uint8_t pad2[64];
uint8_t public_byte;
uint8_t temp;
uint8_t * volatile slot = secret;
