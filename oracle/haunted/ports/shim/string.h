/* Shim for -m32 builds (oracle/haunted/run_m32.py): the pinned image has no 32-bit libc headers.
 * The Kocher examples include this header but call nothing from it. Ours. */
#include <stddef.h>
