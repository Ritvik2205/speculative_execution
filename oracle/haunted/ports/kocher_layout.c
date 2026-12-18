/* Linked with each -m32 rebuild of a Kocher example (oracle/haunted/run_m32.py). Ours, not
 * third-party. Kocher's sources define array1, array1_size, array2 and temp themselves but name no
 * secret: the secret is whatever lies outside array1. Haunted only treats declared bytes as secret,
 * so this file adds one, as the authors' own Kocher litmus file does (`secretarray`).
 *
 *   secret        16 bytes, the only high symbol (-relse-high-sym secret)
 *   kocher_flag   example 09: the int its second argument points to; concrete 0 (from_file), i.e. the
 *                 program has decided x is NOT safe and only a misprediction takes the branch
 *   kocher_x      example 15: the size_t its argument points to; contents low (attacker's)
 */
#include <stdint.h>
#include <stddef.h>

uint8_t secret[16];
int kocher_flag = 0;
size_t kocher_x;
