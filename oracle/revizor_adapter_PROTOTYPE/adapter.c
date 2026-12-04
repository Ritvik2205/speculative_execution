/*
 * PROTOTYPE, throwaway. Ticket: .scratch/revizor-harness-adapter/issues/06-adapter-prototype.md
 *
 * Driver for ONE lifted Revizor program (build/<tag>.S, made by lift.py) plus its plan
 * (build/<tag>.plan). Written from the decisions in tickets 03-05 of that map; reuses the
 * timing pieces of oracle/poc_harness_PROTOTYPE/harness.c. No Revizor code.
 *
 *   test 2: replay. Per plant: 5 warm-ups of input 0, then R rounds of
 *           [inputs 0..k-1 (train, no flush)] + [planted input k, measured].
 *   test 1: speculation off by removing the training. Per plant: R rounds of
 *           [planted input k x5 (train)] + [planted input k, measured].
 *   Both:   SSBD on via prctl (failure -> abstain), pinned CPU.
 *
 * Measured run: sandbox rewrite, regs+flags from the input, clflush all 128 sandbox lines,
 * mfence, 135 lfences, program, then Flush+Reload of the 128 lines in a fresh random order.
 * A set hits in a round if its Main or its Faulty line hits.
 *
 * This binary only MEASURES. It prints one JSON line with every plant's raw hit counts; the
 * verdict (top set == predicted, Binomial threshold, shuffled-plant null, pair scoring) is
 * computed by score.py so the rule lives in one place.
 */
#define _GNU_SOURCE
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <time.h>
#include <x86intrin.h>
#ifdef __linux__
#include <sched.h>
#include <sys/prctl.h>
#ifndef PR_SET_SPECULATION_CTRL
#define PR_SET_SPECULATION_CTRL 53
#define PR_GET_SPECULATION_CTRL 52
#define PR_SPEC_STORE_BYPASS 0
#define PR_SPEC_DISABLE (1UL << 2)
#endif
#endif

#define IN_SIZE 12288
#define NLINE 128
#define NSET 64
#define NPAIR 32
#define FLAG_MASK 0x8d7
#define MAXIN 256
#define MAXPL 4096

void rvzr_run(uint8_t *r14, uint8_t *flush_base);

static uint8_t *r14, *dummy;   /* dummy: 8 KB flushed instead of the sandbox on training runs */
static uint8_t inputs[MAXIN][IN_SIZE];
static uint64_t thr;

/* ---------------------------------------------------------------- rng ----------------------- */
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static void shuffle(int *a, int n) {
    for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1), t = a[i]; a[i] = a[j]; a[j] = t; }
}

/* ---------------------------------------------------------------- timing (from harness.c) --- */
static inline uint64_t time_access(volatile uint8_t *p) {
    unsigned int aux;
    uint64_t t0 = __rdtscp(&aux);
    (void)*p;
    uint64_t t1 = __rdtscp(&aux);
    return t1 - t0;
}
static int cmp_u64(const void *a, const void *b) {
    uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
    return (x > y) - (x < y);
}
static uint8_t calib_buf[8192] __attribute__((aligned(4096)));
static int calibrate(uint64_t *hit_med, uint64_t *miss_med) {
    enum { N = 2001 };
    static uint64_t h[N], m[N];
    volatile uint8_t *p = &calib_buf[4096 + 77 * 16];
    for (int i = 0; i < N; i++) {
        (void)*p;
        h[i] = time_access(p);
        _mm_clflush((void *)p);
        _mm_mfence();
        m[i] = time_access(p);
    }
    qsort(h, N, sizeof h[0], cmp_u64);
    qsort(m, N, sizeof m[0], cmp_u64);
    *hit_med = h[N / 2];
    *miss_med = m[N / 2];
    thr = (*hit_med + *miss_med) / 2;
    return h[N * 95 / 100] < thr && m[N * 5 / 100] > thr;
}

/* ---------------------------------------------------------------- sandbox ------------------- */
static inline uint8_t *line_addr(int i) { return r14 + (i < NSET ? i * 64 : 0x1000 + (i - NSET) * 64); }

static void load_input(const uint8_t *in) {
    memset(r14 - 0x1000, 0, 0x1000);                       /* underflow pad */
    volatile uint64_t *d = (volatile uint64_t *)r14;        /* 8-byte stores, as Revizor */
    const uint64_t *s = (const uint64_t *)in;
    for (int i = 0; i < 0x2000 / 8; i++) d[i] = s[i];
    memcpy(r14 + 0x2000, in + 0x2000, 0x40);
    uint64_t *fl = (uint64_t *)(r14 + 0x2030);
    *fl = (*fl & FLAG_MASK) | 2;
    memset(r14 + 0x2040, 0, 0x1000 - 0x40);                 /* SIMD not loaded; overflow pad */
}

/* one reload: per-line hit bits in a fresh random order */
static void reload(uint8_t *line_hit) {
    int ord[NLINE];
    for (int i = 0; i < NLINE; i++) ord[i] = i;
    shuffle(ord, NLINE);
    for (int j = 0; j < NLINE; j++) {
        int i = ord[j];
        line_hit[i] = time_access(line_addr(i)) <= thr;
    }
}

/* the only call site of the program: training and measured runs share this path */
__attribute__((noinline)) static void exec_input(const uint8_t *in, int measured) {
    load_input(in);
    rvzr_run(r14, measured ? r14 : dummy);
}

typedef struct { int set_hits[NSET], pair_hits[NPAIR], line_hits[NLINE]; } Hits;

static void accumulate(Hits *h, const uint8_t *lh) {
    int sh[NSET];
    for (int s = 0; s < NSET; s++) { sh[s] = lh[s] || lh[s + NSET]; h->set_hits[s] += sh[s]; }
    for (int p = 0; p < NPAIR; p++) h->pair_hits[p] += sh[2 * p] || sh[2 * p + 1];
    for (int i = 0; i < NLINE; i++) h->line_hits[i] += lh[i];
}

/* ---------------------------------------------------------------- schedules ----------------- */
static int k, rounds = 200;

static void with_word(uint8_t *dst, const uint8_t *src, long off, uint64_t v) {
    memcpy(dst, src, IN_SIZE);
    memcpy(dst + off, &v, 8);
}

static void run_test2(const uint8_t *measured, Hits *h) {
    uint8_t lh[NLINE];
    for (int w = 0; w < 5; w++) exec_input(inputs[0], 0);
    for (int r = 0; r < rounds; r++) {
        for (int j = 0; j < k; j++) exec_input(inputs[j], 0);
        exec_input(measured, 1);
        reload(lh);
        accumulate(h, lh);
    }
}

static void run_test1(const uint8_t *measured, Hits *h) {
    uint8_t lh[NLINE];
    for (int r = 0; r < rounds; r++) {
        for (int j = 0; j < 5; j++) exec_input(measured, 0);
        exec_input(measured, 1);
        reload(lh);
        accumulate(h, lh);
    }
}

/* forced architectural access to line 16, then time its 128-byte buddy (17) and a non-buddy (18) */
static void buddy_test(int *buddy, int *control) {
    *buddy = *control = 0;
    for (int r = 0; r < rounds; r++) {
        load_input(inputs[k]);
        for (int i = 0; i < NLINE; i++) _mm_clflush(line_addr(i));
        _mm_mfence();
        (void)*(volatile uint8_t *)line_addr(16);
        _mm_mfence();
        for (volatile int z = 0; z < 200; z++) {}
        if (r & 1) { *control += time_access(line_addr(18)) <= thr; *buddy += time_access(line_addr(17)) <= thr; }
        else       { *buddy += time_access(line_addr(17)) <= thr; *control += time_access(line_addr(18)) <= thr; }
    }
}

static void print_arr(const char *name, const int *a, int n) {
    printf("\"%s\":[", name);
    for (int i = 0; i < n; i++) printf("%s%d", i ? "," : "", a[i]);
    printf("]");
}

int main(int argc, char **argv) {
    const char *plan_path = 0, *name = "?";
    int test = 2, cpu = 2, n_plants = 32, smoke = 0;
    uint64_t seed = 0;
    for (int i = 1; i + 1 < argc; i += 2) {
        const char *a = argv[i], *v = argv[i + 1];
        if (!strcmp(a, "--plan")) plan_path = v;
        else if (!strcmp(a, "--name")) name = v;
        else if (!strcmp(a, "--test")) test = atoi(v);
        else if (!strcmp(a, "--cpu")) cpu = atoi(v);
        else if (!strcmp(a, "--seed")) seed = strtoull(v, 0, 10);
        else if (!strcmp(a, "--rounds")) rounds = atoi(v);
        else if (!strcmp(a, "--plants")) n_plants = atoi(v);
        else if (!strcmp(a, "--smoke")) smoke = atoi(v);   /* Mac/Rosetta: run even without a timing gap; NOT evidence */
        else { fprintf(stderr, "unknown arg %s\n", a); return 2; }
    }
    if (!plan_path) { fprintf(stderr, "--plan required\n"); return 2; }

    /* ---- plan ---- */
    char input_dir[512] = "";
    long word_off = -1;
    int excluded[NSET] = {0}, base_set = -1;
    static int pl_set[MAXPL]; static uint64_t pl_val[MAXPL];
    int n_tab = 0;
    FILE *f = fopen(plan_path, "r");
    if (!f) { perror(plan_path); return 2; }
    char line[1024];
    while (fgets(line, sizeof line, f)) {
        char key[32]; int a; unsigned long long b;
        if (sscanf(line, "%31s", key) != 1) continue;
        if (!strcmp(key, "input_dir")) sscanf(line, "%*s %511s", input_dir);
        else if (!strcmp(key, "k")) sscanf(line, "%*s %d", &k);
        else if (!strcmp(key, "word_off")) sscanf(line, "%*s %ld", &word_off);
        else if (!strcmp(key, "base_set")) sscanf(line, "%*s %d", &base_set);
        else if (!strcmp(key, "excluded")) {
            char *p = line + 8; int n;
            while (sscanf(p, "%d%n", &a, &n) == 1) { excluded[a] = 1; p += n; }
        } else if (!strcmp(key, "plant") && n_tab < MAXPL && sscanf(line, "%*s %d %llu", &a, &b) == 2) {
            pl_set[n_tab] = a; pl_val[n_tab] = b; n_tab++;
        }
    }
    fclose(f);
    if (k < 0 || k >= MAXIN || word_off < 0) { fprintf(stderr, "bad plan\n"); return 2; }
    for (int j = 0; j <= k; j++) {
        char p[700];
        snprintf(p, sizeof p, "%s/input_%04d.bin", input_dir, j);
        FILE *g = fopen(p, "rb");
        if (!g || fread(inputs[j], 1, IN_SIZE, g) != IN_SIZE) { fprintf(stderr, "read %s failed\n", p); return 2; }
        fclose(g);
    }

    /* ---- environment ---- */
    const char *ssbd = "FAILED";
#ifdef __linux__
    cpu_set_t cs;
    CPU_ZERO(&cs);
    CPU_SET(cpu, &cs);
    if (sched_setaffinity(0, sizeof cs, &cs)) perror("sched_setaffinity");
    if (prctl(PR_SET_SPECULATION_CTRL, PR_SPEC_STORE_BYPASS, PR_SPEC_DISABLE, 0, 0) == 0) ssbd = "prctl_disable";
    else perror("prctl ssbd");
#else
    (void)cpu;
#endif

    /* sandbox: underflow pad | Main (r14) | Faulty | GPR init + overflow pad, 8 KB aligned */
    uint8_t *m = mmap(0, 0xA000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED) { perror("mmap"); return 2; }
    memset(m, 0, 0xA000);
    uint8_t *base = (uint8_t *)(((uintptr_t)m + 0x1fff) & ~(uintptr_t)0x1fff);
    r14 = base + 0x1000;
    dummy = mmap(0, 0x2000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (dummy == MAP_FAILED) { perror("mmap dummy"); return 2; }
    memset(dummy, 0, 0x2000);
    if (((uintptr_t)r14 & 0xfff) != 0) { fprintf(stderr, "r14 not page aligned\n"); return 2; }

    if (!seed) seed = __rdtsc();
    rs = seed ? seed : 88172645463325252ULL;

    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    uint64_t hit_med = 0, miss_med = 0;
    int calib_ok = calibrate(&hit_med, &miss_med) || smoke;

    /* ---- no-plant calibration on input k as recorded, with THIS test's own schedule (owner,
     *      2026-12-04: i5 run 261204_201111 showed a test-2-schedule calibration carrying replay
     *      training into the first test-1 plants) + buddy test ---- */
    static Hits cal; memset(&cal, 0, sizeof cal);
    int floor_hits = rounds / 100 > 4 ? rounds / 100 : 4;
    int buddy = 0, control = 0;
    if (calib_ok) {
        if (test == 1) run_test1(inputs[k], &cal); else run_test2(inputs[k], &cal);
        buddy_test(&buddy, &control);
    }
    int hot[NSET];
    for (int s = 0; s < NSET; s++) hot[s] = !smoke && cal.set_hits[s] >= floor_hits;

    /* ---- scorable sets and plants ---- */
    int has_tab[NSET] = {0};
    for (int i = 0; i < n_tab; i++) has_tab[pl_set[i]] = 1;
    int scor[NSET], S = 0;
    for (int s = 0; s < NSET; s++) if (has_tab[s] && !excluded[s] && !hot[s]) scor[S++] = s;
    shuffle(scor, S);

    static Hits ph[MAXPL];
    int p_set[MAXPL]; uint64_t p_val[MAXPL];
    static uint8_t planted[IN_SIZE];
    if (n_plants > MAXPL) n_plants = MAXPL;
    int ran = calib_ok && S > 0;
    for (int j = 0; ran && j < n_plants; j++) {
        int s = scor[j % S], c = 0, pick;
        for (int i = 0; i < n_tab; i++) c += pl_set[i] == s;
        pick = rnd() % c;
        for (int i = 0; i < n_tab; i++) if (pl_set[i] == s && pick-- == 0) { p_val[j] = pl_val[i]; break; }
        p_set[j] = s;
        memset(&ph[j], 0, sizeof ph[j]);
        with_word(planted, inputs[k], word_off, p_val[j]);
        (test == 2 ? run_test2 : run_test1)(planted, &ph[j]);
    }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double secs = (t1.tv_sec - t0.tv_sec) + (t1.tv_nsec - t0.tv_nsec) / 1e9;

    /* ---- output: one JSON line ---- */
    printf("{\"program\":\"%s\",\"plan\":\"%s\",\"test\":%d,\"ssbd\":\"%s\",\"seed\":%llu,\"rounds\":%d,"
           "\"calib_schedule\":%d,\"k\":%d,\"word_off\":%ld,\"base_set\":%d,\"calib_ok\":%d,\"hit_med\":%llu,\"miss_med\":%llu,\"thr\":%llu,"
           "\"floor\":%d,\"buddy_hits\":%d,\"buddy_control_hits\":%d,\"S\":%d,\"seconds\":%.3f,"
           "\"addr_rvzr_run\":%llu,\"addr_r14\":%llu,\"addr_exec_input\":%llu,",
           name, plan_path, test, ssbd, (unsigned long long)seed, rounds, test == 1 ? 1 : 2, k, word_off, base_set, calib_ok,
           (unsigned long long)hit_med, (unsigned long long)miss_med, (unsigned long long)thr, floor_hits,
           buddy, control, S, secs, (unsigned long long)(uintptr_t)rvzr_run,
           (unsigned long long)(uintptr_t)r14, (unsigned long long)(uintptr_t)exec_input);
    print_arr("excluded_static", excluded, NSET); printf(",");
    print_arr("hot", hot, NSET); printf(",");
    print_arr("calib_set_hits", cal.set_hits, NSET); printf(",");
    print_arr("calib_line_hits", cal.line_hits, NLINE); printf(",\"plants\":[");
    for (int j = 0; ran && j < n_plants; j++) {
        printf("%s{\"set\":%d,\"value\":%llu,", j ? "," : "", p_set[j], (unsigned long long)p_val[j]);
        print_arr("set_hits", ph[j].set_hits, NSET); printf(",");
        print_arr("pair_hits", ph[j].pair_hits, NPAIR); printf(",");
        print_arr("line_hits", ph[j].line_hits, NLINE); printf("}");
    }
    printf("]}\n");
    return 0;
}
