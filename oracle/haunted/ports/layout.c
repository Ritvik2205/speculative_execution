/* Memory the ported gadgets see, under the harness contract's names
 * (oracle/conformance/README.md): array1, array1_size, array2, temp, and for store bypass
 * ptr_slow and slot. Ours, not third-party. Built with -m32 -static -nostdlib -fno-common.
 *
 * What Haunted sees (oracle/haunted/run_haunted.py writes the memory file):
 *   array1_size, ptr_slow  concrete, loaded from the binary (`@[addr,4] from_file`)
 *   secret                 high (-relse-high-sym secret): the only secret bytes
 *   everything else        low symbolic: array1's contents, slot's stale value, the stack
 */
#include <stdint.h>

uint32_t array1_size = 16;
uint8_t array1[16];
uint8_t pad1[64];
uint8_t secret[16];
uint8_t array2[256 * 512];
volatile uint8_t temp;
uint32_t slot;              /* store bypass: holds the stale (attacker's) index before the store */
uint32_t *ptr_slow = &slot; /* the store's address; on the i5 it is flushed so it resolves late */
