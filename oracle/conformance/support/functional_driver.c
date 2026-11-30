/* Functional smoke driver for the conformance samples.
 *
 * Calls victim() with every in-bounds index and checks that it returns
 * (no crash, no hang, stack intact). It proves nothing about speculation;
 * the proof-of-concept harness does that. Symbols mirror the harness contract.
 */
#include <stdint.h>
#include <string.h>

#define STRIDE 4096 /* large enough for the stride-4096 sample; in-bounds calls only touch index 0 */
#define NVAL 256

uint64_t array1_size = 16;
uint8_t array1[16];
uint8_t array2[NVAL * STRIDE];
uint8_t temp = 1;
uint64_t slot;
uint64_t *ptr_slow = &slot;

void victim(uint64_t x);

#ifdef DEFINE_FNPTR
void *fnptr; /* only the V2 samples define and use fnptr themselves */
#endif

int main(void) {
    memset(array2, 1, sizeof array2);
    for (int rep = 0; rep < 3; rep++) {
        for (uint64_t x = 0; x < array1_size; x++) {
            slot = 0;
            victim(x);
        }
    }
    return 0;
}
