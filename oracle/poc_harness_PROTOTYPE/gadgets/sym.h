/* PROTOTYPE. Symbol naming shim so the same gadget assembles on Linux (i5) and macOS (smoke only). */
#ifdef __APPLE__
#define S(x) _##x
#else
#define S(x) x
#endif
