/* Shim for -m32 builds (oracle/haunted/run_m32.py): binutils ansidecl.h is not in the image.
 * Kocher example 11ker uses only its PTR macro. Ours. */
#define PTR void *
