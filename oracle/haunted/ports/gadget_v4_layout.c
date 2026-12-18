/* Linked with the -m32 build of qemu_data/xisa/gadget_v4.c (oracle/haunted/run_m32.py). Ours.
 * Mirrors c_vulns/c_code/spectre_v4.c's attack: the pointer slot still points at the secret when
 * the store redirects it to the safe buffer.
 *
 *   slot, slot_cell, safe   concrete (from_file): slot = &slot_cell, slot_cell = &secret[0] (stale),
 *                           safe = &public_area[0]
 *   secret                  16 bytes, the only high symbol
 *   public_area, probe      low contents
 */
#include <stdint.h>

uint8_t probe[256 * 64];
uint8_t secret[16];
uint8_t public_area[64];
uint8_t *slot_cell = secret;
uint8_t **slot = &slot_cell;
uint8_t *safe = public_area;
