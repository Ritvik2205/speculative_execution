/* Bounds-check-bypass victims, written for the v58 training set (ticket 67).
 *
 * Each function checks an index or offset against a bound held in memory, reads with it, and uses what it
 * read in a later address. That is the shape of Spectre V1; whether a build of a function leaks is decided
 * on hardware, never by this file. The functions are ordinary-looking on purpose: the check, the read and
 * the use sit among other work, and no function measures time or flushes anything.
 * No code is copied from published gadget collections, which stay available as test data.
 *
 * One function = one cluster in every split. No calls: the analysis stops at a call. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long u64;
typedef int i32;
typedef long i64;
#define NULL ((void *)0)

/* ---- lexers, parsers, text ---- */
struct reader { const u8 *buf; u64 pos; u64 len; u32 line; u32 col; };
struct cclass { u32 flags; u32 fold; u64 pad[7]; };
extern struct cclass char_info[256];

u32 lex_peek_class(struct reader *r, u64 ahead) {
    u64 at = r->pos + ahead;
    if (at >= r->len) return 0;
    return char_info[r->buf[at]].flags;
}

int lex_skip_space(struct reader *r) {
    while (r->pos < r->len && (char_info[r->buf[r->pos]].flags & 4)) {
        r->col++;
        r->pos++;
    }
    return (int)r->col;
}

struct token { u32 kind; u32 start; u32 end; u32 link; };
struct parser { struct token *toks; u32 ntoks; u32 cur; const u64 *prec; u64 depth; };

u64 parse_precedence(struct parser *p, u32 i) {
    if (i >= p->ntoks) return 0;
    struct token *t = &p->toks[i];
    p->depth++;
    return p->prec[t->kind * 8];
}

int parse_follow_link(struct parser *p, u32 i) {
    if (p->cur + i < p->ntoks) {
        u32 l = p->toks[p->cur + i].link;
        return (int)p->toks[l].kind;
    }
    return -1;
}

u32 utf8_width(const u8 *s, i64 i, const i64 *n, const u32 *widths) {
    if (i < 0 || i >= *n) return 1;
    u8 c = s[i];
    if (c < 0x80) return widths[c * 16];
    return widths[(c & 0x3f) * 16 + 2048];
}

/* ---- network and file formats ---- */
struct pkt { const u8 *data; const u8 *end; u16 proto; u16 hlen; };
struct handler { u64 hits; u64 bytes; u64 limit; u64 pad[5]; };
extern struct handler handlers[256];

int pkt_count_option(struct pkt *p, u64 off) {
    const u8 *o = p->data + off;
    if (o >= p->end) return -1;
    handlers[*o].hits++;
    return 0;
}

u64 pkt_limit_for(struct pkt *p, u32 off) {
    u64 have = (u64)(p->end - p->data);
    if (off < have) {
        u8 type = p->data[off];
        if (handlers[type].limit > have) return have;
        return handlers[type].limit;
    }
    return 0;
}

struct section { u32 type; u32 flags; u64 offset; u64 size; u32 link; u32 info; };
struct image { struct section *sec; u64 nsec; const u64 *type_name; u64 strsize; };

u64 image_section_name(const struct image *im, u64 idx) {
    if (idx >= im->nsec) return 0;
    return im->type_name[im->sec[idx].type * 8UL];
}

u64 image_linked_size(const struct image *im, u32 idx, u64 *out) {
    if (idx < im->nsec) {
        const struct section *s = im->sec + idx;
        *out = s->offset;
        return im->sec[s->link].size;
    }
    *out = 0;
    return 0;
}

/* ---- interpreters ---- */
struct value { u64 tag; struct value *ref; };
struct frame { struct value *slots; i32 nslots; i32 pc; struct frame *up; };

struct value *vm_load_local(struct frame *f, i32 n) {
    if (n < 0 || n >= f->nslots) return NULL;
    struct value *v = f->slots[n].ref;
    if (v->tag == 7) return v->ref;
    return v;
}

struct op_info { u8 args; u8 pushes; u16 cost; u32 pad[15]; };
extern const struct op_info op_table[256];

int vm_op_cost(const u8 *code, const u32 *ncode, u32 pc) {
    int cost = 1;
    if (pc < *ncode) cost += op_table[code[pc]].cost;
    return cost;
}

struct module { u64 **consts; u32 nconst; u32 refs; };
u64 vm_const_head(struct module *m, u32 k) {
    m->refs++;
    if (k >= m->nconst) return ~0UL;
    return *m->consts[k];
}

/* ---- containers ---- */
struct vec { void **items; u64 count; u64 cap; };
struct item { u32 id; u32 weight; struct item *next; };

u32 vec_item_weight(const struct vec *v, u64 i) {
    if (i < v->count) return ((const struct item *)v->items[i])->weight;
    return 0;
}

struct item *vec_second(const struct vec *v, u64 i) {
    struct item *it = NULL;
    if (v->count > i) {
        it = v->items[i];
        it = it->next;
    }
    return it;
}

void vec_mark(struct vec *v, u64 i, u32 w) {
    if (i >= v->count) return;
    struct item *it = v->items[i];
    it->weight = w;
}

struct ring { u32 head; u32 tail; u32 size; u32 mask; u32 *slot; u64 *payload; };
u64 ring_peek(const struct ring *r, u32 n) {
    u32 used = r->tail - r->head;
    if (n >= used) return 0;
    return r->payload[r->slot[r->head + n] * 8UL];
}

struct htab { u32 nbuckets; u32 used; u32 *bucket; struct { u64 key; u32 next; u32 pad; } *ent; };
u64 htab_first_key(const struct htab *h, u32 b) {
    if (b > h->nbuckets - 1) return 0;
    return h->ent[h->bucket[b]].key;
}

struct tree { struct { i32 left, right; u64 key; } *node; i32 n; };
int tree_step(const struct tree *t, i32 at, u64 key) {
    if ((u32)at >= (u32)t->n) return -1;
    i32 c = key < t->node[at].key ? t->node[at].left : t->node[at].right;
    return (int)t->node[c].key;
}

struct bitmap { const u8 *bits; u64 nbits; const u32 *popcnt; };
u32 bitmap_byte_weight(const struct bitmap *b, u64 bit) {
    if (bit >= b->nbits) return 0;
    return b->popcnt[b->bits[bit >> 3] * 16];
}

/* ---- permissions, handles ---- */
struct cred { u32 uid; u32 role; };
struct file { u32 mode; u32 owner; struct cred *cred; u64 pos; };
struct fdtable { u32 max; u32 open; struct file **fd; };

i64 fd_position(const struct fdtable *t, u32 fd) {
    struct file *f;
    if (fd >= t->max) return -9;
    f = t->fd[fd];
    if (!f) return -9;
    return (i64)f->pos;
}

u32 fd_role(const struct fdtable *t, i32 fd, u32 want) {
    if (fd >= 0 && (u32)fd < t->max) {
        const struct file *f = t->fd[fd];
        if (f->mode & want) return f->cred->role;
    }
    return 0;
}

struct acl { u16 *group_of; u32 nusers; u32 ngroups; u64 *rights; };
int acl_allows(const struct acl *a, u32 user, u64 want) {
    if (user >= a->nusers) return 0;
    return (a->rights[a->group_of[user] * 8UL] & want) == want;
}

struct slot { u32 gen; u32 idx; };
struct pool { struct slot *slot; u8 *obj; u32 nslot; u32 objsize; };
u8 pool_first_byte(const struct pool *p, u64 handle) {
    u32 i = (u32)handle;
    if (i >= p->nslot) return 0;
    return p->obj[(u64)p->slot[i].idx * 64];
}

/* ---- images, audio, numeric ---- */
struct img { const u8 *px; u32 w, h; const u32 *pal; };
u32 img_pixel(const struct img *m, u32 x, u32 y) {
    if (x >= m->w || y >= m->h) return 0;
    return m->pal[m->px[y * m->w + x] * 16];
}

u32 img_blend(const struct img *m, u64 i, u32 under) {
    u32 c = under;
    if (i < (u64)m->w * m->h) {
        c = m->pal[m->px[i] * 32];
        c = ((c >> 1) & 0x7f7f7f7f) + ((under >> 1) & 0x7f7f7f7f);
    }
    return c;
}

struct sampler { const i32 *step; i32 nstep; const i64 *gain; i64 last; };
void sampler_advance(struct sampler *s, i32 i) {
    if (i < s->nstep && i >= 0) s->last += s->gain[(i64)s->step[i] * 8];
}

struct sparse { u32 *row; u32 *col; u32 nrow; u64 *val; };
u64 sparse_first(const struct sparse *m, u32 r) {
    if (r + 1 > m->nrow) return 0;
    return m->val[(u64)m->row[r] << 3];
}

/* ---- the index itself comes from memory ---- */
struct req { u32 op; u32 idx; u64 arg; };
struct dev { u32 nregs; u32 pad; u64 *regs; u64 *shadow; };
u64 dev_read(struct dev *d, const struct req *q) {
    if (q->idx >= d->nregs) return 0;
    return *(u64 *)d->regs[q->idx];
}

int dev_write(struct dev *d, const struct req *q) {
    u32 i = q->idx;
    if (i < d->nregs) {
        u64 *to = (u64 *)d->shadow[i];
        *to = q->arg;
        return 0;
    }
    return -22;
}

struct msg { u8 type; u8 len; u16 sub; u32 body; };
struct proto { const u16 *map; u32 nmap; const u32 *cost; };
u32 proto_cost(const struct proto *p, const struct msg *m) {
    u32 total = m->len;
    if (m->sub < p->nmap) total += p->cost[p->map[m->sub] * 16UL];
    return total;
}

/* ---- bound in a global ---- */
extern u32 table_len;
extern u8 table[];
extern u64 weight[];
u64 global_weight(u64 i) {
    if (i >= table_len) return 0;
    return weight[table[i] * 64UL];
}

extern u32 *n_users;
extern struct item *users[];
int user_id(i64 i) {
    if (i >= 0 && i < (i64)*n_users) return (int)users[i]->id;
    return -1;
}

extern u64 name_off[], name_total;
extern const u8 names[];
int name_initial(u32 i) {
    int c = '?';
    if (i < name_total) c = names[name_off[i]];
    return c;
}

/* ---- longer paths: work between check, read and use ---- */
struct stats { u64 n, sum, max; };
u64 hist_add(struct stats *st, const u8 *v, u64 i, const u64 *limit, u64 *hist) {
    if (i >= *limit) { st->max = 0; return 0; }
    u64 x = v[i];
    st->n++;
    st->sum += x;
    if (x > st->max) st->max = x;
    return ++hist[x * 8];
}

u32 crc_step(const u8 *p, u64 i, const u64 *n, const u32 *tab, u32 crc) {
    if (i < *n) crc = tab[((crc ^ p[i]) & 0xff) * 16] ^ (crc >> 8);
    return crc;
}

u64 path_component(const u8 *s, const u32 *starts, u32 k, const u32 *nstarts, const u64 *hash) {
    if (k >= *nstarts) return 5381;
    u32 at = starts[k];
    u64 h = 5381 * 33 + 47;
    return h ^ hash[s[at] * 8UL];
}

struct cache { u64 *tag; u32 *way; u32 sets; u32 ways; u64 *line; };
u64 cache_lookup(const struct cache *c, u64 set, u64 tag) {
    if (set >= c->sets) return 0;
    u32 w = c->way[set];
    u64 l = c->line[w * 8UL];
    return c->tag[set] == tag ? l : l >> 1;
}

int range_check_both(const i32 *lo, const i32 *hi, const i32 *map, i32 i, const u8 *out) {
    if (i < *lo || i > *hi) return -1;
    return out[(i64)map[i - 5] * 64];
}

u32 clamp_then_read(const u32 *len, const u8 *a, u32 i, const u32 *t) {
    u32 r = 3;
    if (i >= *len) goto out;
    r = a[i];
    r = t[r << 4];
out:
    return r;
}

struct seg { u64 base, limit; };
u64 seg_translate(const struct seg *s, u64 va, u64 *fault) {
    if (va >= s->limit) { *fault = va; return 0; }
    u64 *pte = *(u64 **)(s->base + va * 8);
    return *pte & ~1UL;
}

struct sched { u32 ncpu; u32 cur; struct { struct item *q; u64 load; } *cpu; };
u32 sched_head(struct sched *s, u32 c) {
    if (c < s->ncpu) {
        s->cur = c;
        struct item *q = s->cpu[c].q;
        return q->id + q->weight;
    }
    return s->cur;
}

struct dict { const u32 *idx; const u32 *n; const u64 *entry; u64 miss; };
u64 dict_get(struct dict *d, u32 h) {
    u32 n = *d->n;
    if (h >= n) { d->miss++; return 0; }
    u32 e = d->idx[h];
    return d->entry[e * 16UL] + d->entry[e * 16UL + 1];
}

int two_level(const u16 *l1, const u32 *n1, const u16 *l2, u32 cp) {
    u32 hi = cp >> 7;
    if (hi >= *n1) return 0;
    return l2[(u32)l1[hi] * 128 + (cp & 0x7f)];
}

struct str { u32 len; u32 hash; const u8 *p; };
int str_rank(const struct str *s, u32 i, const u8 *order) {
    if (!s->p) return 0;
    if (i >= s->len) return 0;
    return order[s->p[i] * 64UL];
}

i32 min_child(const i32 *heap, const u32 *n, u32 i, const i32 *prio) {
    u32 c = 2 * i + 1;
    if (c >= *n) return -1;
    return prio[(i64)heap[c] * 16];
}

u64 env_pick(u64 *const *env, const u64 *n, u64 i, u64 dflt) {
    u64 r = dflt;
    if (i < *n) {
        const u64 *e = env[i];
        r = e[1] ? e[1] : dflt;
    }
    return r;
}
