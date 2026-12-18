/* Context variant of qemu_data/xisa/gadget_v4.c, ours, never scored (oracle/haunted/run_m32.py):
 * identical except that the transmitter is a load (temp &= probe[v<<6]) instead of a store
 * (probe[v<<6] = 1). */
#include <stdint.h>
extern uint8_t probe[]; extern uint8_t **slot; extern uint8_t *safe;
uint8_t temp;
void gadget(void){ *slot = safe; __asm__ __volatile__("":::"memory"); uint8_t v=*(*slot); temp &= probe[v<<6]; }
