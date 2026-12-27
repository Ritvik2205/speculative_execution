/* Second set of bounds-check-bypass victims for v58 (ticket 67), of ordinary function size.
 *
 * The first set (v58/victims) was too small: median 15 instructions and no calls, so "has a call" told safe
 * compiled code from leaks. Here each function does a job around the check, the read and the use: argument
 * tests, counters, loops, logging, clean-up. The leak sits near the start, in the middle or near the end.
 * Whether a build leaks is decided on hardware, never by this file. No code is copied from published gadget
 * collections or from any package. No function measures time or flushes anything.
 *
 * Calls stand on side branches, on error paths, or after the use: the analysis follows a path up to its
 * first call. The bound lies in a cache line of its own (a global, a pointer, or a far field), because the
 * harness cannot test a bound that shares a line with data the leak needs.
 *
 * One function = one cluster in every split. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long u64;
typedef int i32;
typedef long i64;
#define NULL ((void *)0)

extern int log_event(int code, u64 a, u64 b);
extern int report(const void *who, int err);
extern int lock(void *l);
extern int unlock(void *l);
extern int emit(void *out, u64 v);
extern int grow(void *obj, u64 want);
extern int notify(void *obj, u32 what);
extern int release(void *obj);

/* ================= the use comes early, the work follows ================= */

struct lexer { const u8 *buf; const u32 *cls; u64 pos; u32 line, col; u32 errors, depth; u64 mark; u64 pad[3]; u64 last; };
u32 lex_next_class(struct lexer *lx, u64 ahead, void *out) {
    u64 at = lx->pos + ahead;
    if (at > lx->last) {
        lx->errors++;
        report(lx, 3);
        return 0;
    }
    u32 c = lx->cls[lx->buf[at] * 16];
    if (c & 1) {
        lx->line++;
        lx->col = 0;
    } else if (c & 2) {
        lx->col = (lx->col + 8) & ~7u;
    } else {
        lx->col++;
    }
    if (c & 4) lx->depth++;
    if ((c & 8) && lx->depth) lx->depth--;
    lx->pos = at + 1;
    if (lx->depth > 200) {
        report(lx, 9);
        lx->depth = 200;
    }
    emit(out, c);
    return c >> 4;
}

struct route { u32 next, metric; u64 hits; };
struct router { const u16 *port_of; struct route *routes; u64 seen, dropped; void *log; u32 debug, epoch; u64 pad[4]; u32 last_port; };
int route_packet(struct router *r, u32 port, u32 size, void *q) {
    if (port > r->last_port) {
        r->dropped++;
        return -1;
    }
    struct route *t = &r->routes[r->port_of[port] * 4UL];
    u32 metric = t->metric;
    r->seen += size;
    if (metric > 15) {
        r->dropped++;
        if (r->debug) log_event(1, port, metric);
        return -2;
    }
    u32 cost = metric;
    for (u32 s = size; s > 64; s >>= 1) cost = cost * 3 + (s & 1);
    if (cost > 1000) {
        notify(q, cost);
        cost = 1000;
    }
    if (emit(q, cost) < 0) return -3;
    r->epoch++;
    return (int)cost;
}

struct glyph { u32 w, h, adv, flags; };
extern u64 n_glyph_map;
u32 text_advance(const u8 *map, const struct glyph *g, u64 ch, u32 scale, u32 *pen, void *cache) {
    u32 adv = 8;
    if (ch < n_glyph_map) {
        const struct glyph *x = &g[map[ch] * 4UL];
        adv = x->adv;
        if (x->flags & 1) adv += x->w;
        if (x->flags & 2) adv = adv * 3 / 2;
    } else {
        log_event(7, ch, 0);
    }
    adv = adv * scale >> 6;
    if (*pen + adv > 4096) {
        notify(cache, 2);
        *pen = 0;
    }
    *pen += adv;
    if (adv == 0) grow(cache, scale);
    return adv;
}

struct inode { u32 mode, uid, gid, links; u64 size, blocks; };
struct fsys { const u32 *imap; struct inode *tab; void *journal; u64 reads, fails; u32 ro, dirty; u64 pad[4]; u64 ninodes; };
i64 fs_stat_size(struct fsys *fs, u64 ino, u32 uid, u64 *blocks) {
    if (ino >= fs->ninodes) goto bad;
    struct inode *n = fs->tab + fs->imap[ino];
    u32 mode = n->mode;
    if (n->uid != uid && !(mode & 4)) goto bad;
    u64 sz = n->size;
    *blocks = (sz + 511) >> 9;
    fs->reads++;
    if ((mode & 0xf000) == 0x4000) {
        sz = n->links * 32UL;
        if (!fs->ro) {
            fs->dirty = 1;
            notify(fs->journal, 4);
        }
    }
    if (sz > 1UL << 40) {
        report(fs, 27);
        return -27;
    }
    return (i64)sz;
bad:
    fs->fails++;
    log_event(5, ino, uid);
    return -13;
}

u64 dict_expand(const u16 *codes, const u32 *last_code, const u64 *words, u32 code, u8 *dst, u32 room, void *err) {
    if (code > *last_code) {
        report(err, 2);
        return 0;
    }
    u64 w = words[codes[code] * 8UL];
    u32 n = 0;
    while (w && n < room && n < 8) {
        u8 b = (u8)w;
        if (b == '\r') {
            dst[n] = '\n';
        } else {
            dst[n] = b;
        }
        n++;
        w >>= 8;
    }
    if (n == room) {
        grow(err, room * 2UL);
        return n;
    }
    dst[n] = 0;
    return n + 1;
}

struct task { u32 state, prio; u64 ran, due; void *lock; };
struct queue { struct task **slot; u64 now, picks; void *lock; u32 idle, boost; u64 pad[5]; i64 nslot; };
int sched_pick(struct queue *q, i64 i, u64 slice) {
    if (i < 0 || i >= q->nslot) {
        q->idle++;
        return -1;
    }
    struct task *t = q->slot[i];
    u32 st = t->state;
    u32 pr = t->prio;
    if (st != 1) {
        if (st == 3) log_event(3, (u64)i, st);
        return 0;
    }
    q->picks++;
    t->ran += slice;
    if (t->ran > t->due) {
        t->due += slice * (pr + 1);
        t->state = 2;
        lock(q);
        q->boost = pr;
        unlock(q);
        notify(t, pr);
    }
    q->now += slice;
    return (int)pr + 1;
}

extern u32 opcode_last;
extern u32 trace_on;
u32 vm_decode(const u8 *kind, const u32 *cost, u32 op, u64 *budget, u32 *stack, void *vm) {
    if (op > opcode_last) return report(vm, 1) - 1u;
    u32 c = cost[kind[op] * 32];
    u32 args = c & 7;
    u64 left = *budget;
    if (left < c) {
        notify(vm, 8);
        *budget = 0;
        return 0;
    }
    *budget = left - c;
    if (*stack < args) {
        log_event(4, op, args);
        return 0;
    }
    *stack -= args;
    if (c & 0x100) *stack += 1;
    if (c & 0x200) *stack += 2;
    if (trace_on) emit(vm, op);
    return c;
}

struct mixer { const u8 *bank; const i32 *gain; i64 acc; i32 lo, hi; u32 clips, mute; void *dev; u64 pad[3]; i32 nbank; };
i32 mix_sample(struct mixer *m, i32 ch, i32 s) {
    i32 g = 0;
    if (ch >= 0 && ch < m->nbank) g = m->gain[m->bank[ch] * 16];
    else m->mute++;
    i64 v = m->acc + (i64)g * s;
    i32 out = (i32)(v >> 8);
    if (out > m->hi) {
        out = m->hi;
        m->clips++;
    } else if (out < m->lo) {
        out = m->lo;
        m->clips++;
    }
    m->acc = v - ((i64)out << 8);
    if (m->clips > 1000) {
        notify(m->dev, m->clips);
        m->clips = 0;
    }
    if (m->mute > 32) report(m, 6);
    return out;
}

struct zone { u64 base; u32 kind, refs; };
u64 zone_lookup(const u32 *ids, const u64 *nids, struct zone *z, u64 id, u64 off, void *stats) {
    u64 pa = 0;
    if (id < *nids) {
        struct zone *e = z + ids[id];
        pa = e->base;
        if (e->kind == 2) pa ^= 0x1000;
        pa += off & 0xfff;
        e->refs++;
        if (e->refs > 0xffff) {
            release(e);
            e->refs = 1;
        }
    } else {
        log_event(11, id, off);
    }
    u32 h = 0;
    for (u64 k = pa; k; k >>= 12) h = h * 31 + (u32)(k & 0xfff);
    emit(stats, h);
    if (off >> 12) return ~0UL;
    return pa;
}

struct cookie { const u8 *tag; const u64 *owner; u64 last, misses; u32 strict, pad0; void *audit; u64 pad[4]; u64 last_tag; };
int cookie_verify(struct cookie *c, u64 slot, u64 who, u32 flags) {
    if (slot > c->last_tag) {
        c->misses++;
        if (c->misses % 16 == 0) log_event(13, slot, c->misses);
        return -1;
    }
    u64 o = c->owner[c->tag[slot] * 8UL];
    int ok = 1;
    if (o != who) {
        ok = 0;
        if ((flags & 2) && (o & 0xffff) == (who & 0xffff)) ok = 2;
        if ((flags & 4) && !(o >> 32)) ok = 3;
    }
    if (!ok) {
        notify(c->audit, flags);
        if (c->strict) {
            lock(c);
            c->last = 0;
            unlock(c);
        }
        return 0;
    }
    c->last = slot;
    return ok;
}

struct page { u32 nitems, flags; const u8 *items; u32 next, crc; };
u32 btree_child(struct page **pages, const u32 *last_page, u32 pg, const u32 *weight, u32 key, void *pager) {
    if (pg > *last_page) {
        report(pager, 11);
        return 0;
    }
    struct page *p = pages[pg];
    u32 n = p->nitems;
    u32 lo = 0, hi = n & 63;
    while (lo < hi) {
        u32 mid = (lo + hi) >> 1;
        if (weight[mid] < key) lo = mid + 1;
        else hi = mid;
    }
    if (lo == (n & 63)) {
        if (p->flags & 1) return p->next;
        notify(pager, pg);
    }
    if (p->flags & 8) {
        log_event(2, pg, lo);
        release(pager);
    }
    return lo + 1;
}

/* ================= the leak is in the middle ================= */

struct hdr { u8 ver, hlen; u16 proto; u32 seq; };
struct pstat { u64 pkts, bytes, bad; };
struct stack { const u8 *map; u64 *hits; struct pstat st; u32 verbose, gen; void *lock; u64 pad[3]; u32 nproto; };
int proto_input(struct stack *s, const struct hdr *h, u32 len, void *sock) {
    if (len < 20) {
        s->st.bad++;
        return -1;
    }
    u32 hl = (h->hlen & 15) * 4;
    if (hl > len) {
        s->st.bad++;
        log_event(20, hl, len);
        return -2;
    }
    if (h->ver != 4 && s->verbose) log_event(21, h->ver, 0);
    u32 body = len - hl;
    s->st.pkts++;
    s->st.bytes += body;
    u32 p = h->proto;
    if (p >= s->nproto) {
        s->st.bad++;
        report(s, 93);
        return -93;
    }
    u64 n = ++s->hits[s->map[p] * 8UL];
    if (n == 1) notify(sock, p);
    if (body > 1400) {
        emit(sock, body - 1400);
        body = 1400;
    }
    s->gen++;
    return (int)body;
}

struct cell { u32 type, len; u64 val; };
struct sheet { struct cell **rows; u64 sum, used; u32 err, dirty; void *undo; u64 pad[5]; i32 nrows; i32 ncols; };
u64 sheet_read(struct sheet *s, i32 row, i32 delta, u32 mode, void *view) {
    i32 r = row;
    if (mode & 1) r += delta;
    else if (mode & 2) r -= delta;
    if (mode & 4) {
        r = r * 2 + 1;
        s->dirty |= 4;
    }
    if (s->err) {
        report(s, (int)s->err);
        s->err = 0;
    }
    u64 v = 0;
    if (r >= 0 && r < s->nrows) {
        struct cell *c = s->rows[r];
        v = c->val;
        if (c->type == 1) v = (v << 32) >> 32;
        s->used++;
    } else {
        s->err = 5;
    }
    s->sum += v;
    if (s->dirty) {
        notify(view, s->dirty);
        s->dirty = 0;
    }
    if (mode & 8) emit(view, v);
    return v;
}

extern u32 sym_last;
u64 sym_resolve(const u32 *hash, const u64 *addr, u32 name, u32 seed, u32 weak, void *ld) {
    u32 h = name ^ seed;
    if (seed & 1) h = (h >> 3) | (h << 29);
    h &= 0xffff;
    if (weak && seed == 0) {
        log_event(31, name, weak);
        h = 1;
    }
    if (h > sym_last) {
        if (!weak) report(ld, 31);
        return 0;
    }
    u64 a = addr[hash[h]];
    if (a == 0) {
        if (weak) return 0;
        report(ld, 32);
        return 0;
    }
    if (a & 1) {
        a &= ~1UL;
        notify(ld, name);
    }
    return a + (seed >> 8);
}

struct pool { u8 *owner; u32 *quota; u64 free, total; u32 waiters, low; void *lock; u64 pad[4]; u64 last_obj; };
int pool_release(struct pool *p, u64 h, u32 who, u32 *left) {
    u64 i = h & 0xffffffff;
    u32 gen = (u32)(h >> 32);
    if (who == 0) return -22;
    if (gen & 0x80000000u) {
        log_event(40, h, who);
        gen &= 0x7fffffff;
    }
    if (p->free > p->total) {
        report(p, 40);
        return -5;
    }
    if (i <= p->last_obj) {
        u32 q = p->quota[p->owner[i] * 16];
        if (q == who) p->free++;
        *left = q;
    } else {
        *left = 0;
        return -9;
    }
    if (p->waiters && p->free > p->low) {
        lock(p);
        p->waiters--;
        unlock(p);
        notify(p, gen);
    }
    return 0;
}

struct token { u32 kind, line, a, b; };
struct parser { struct token *tok; const u32 *prec; u32 cur, depth; u32 errs, last; void *arena; u64 pad[4]; u32 last_tok; };
int parse_binary(struct parser *p, u32 min, u32 skip) {
    u32 at = p->cur;
    if (p->depth > 100) {
        report(p, 50);
        return -1;
    }
    p->depth++;
    if (skip) {
        at += skip;
        p->last = at;
    }
    if (at > p->last_tok) {
        p->depth--;
        p->errs++;
        return -2;
    }
    u32 k = p->tok[at].kind;
    u32 pr = p->prec[k * 4];
    if (pr < min) {
        p->depth--;
        return 0;
    }
    if (pr & 0x80) {
        pr &= 0x7f;
        p->errs++;
    }
    p->cur = at + 1;
    if (grow(p->arena, 48)) return -3;
    emit(p->arena, pr);
    p->depth--;
    return (int)pr;
}

struct tile { u16 w, h; u32 fmt; };
u32 image_fetch(const u8 *px, const u64 *last_px, const u32 *pal, u32 x, u32 y, u32 stride, struct tile *t, void *out) {
    u32 tw = t->w, th = t->h;
    if (tw && x > tw) x -= tw;
    if (th && y > th) y -= th;
    if (t->fmt == 9) {
        report(t, 9);
        return 0;
    }
    u64 at = (u64)y * stride + x;
    u32 c = 0xff000000u;
    if (at <= *last_px) c = pal[px[at] * 16];
    u32 r = c & 0xff, g = (c >> 8) & 0xff, b = (c >> 16) & 0xff;
    if (t->fmt & 1) {
        u32 l = (r * 77 + g * 150 + b * 29) >> 8;
        r = g = b = l;
    }
    if (t->fmt & 2) {
        u32 s = r;
        r = b;
        b = s;
    }
    c = r | g << 8 | b << 16;
    emit(out, c);
    return c;
}

struct field { u32 off, kind; };
struct schema { const u16 *idx; struct field *f; u64 reads; u32 cached, hit; u64 pad[5]; i32 nidx; };
i64 record_offset(struct schema *s, i32 col, u32 row, u32 rowsz, void *cur) {
    u64 base = (u64)row * rowsz;
    if (rowsz > 65536) {
        report(cur, 60);
        return -1;
    }
    if (col < 0) {
        log_event(60, (u64)col, row);
        return -2;
    }
    s->reads++;
    if (s->cached == (u32)col + 1) s->hit++;
    s->cached = (u32)col + 1;
    if (col >= s->nidx) return -3;
    struct field *f = &s->f[s->idx[col] * 8UL];
    u32 o = f->off;
    if (f->kind == 3) {
        o += 8;
        notify(cur, o);
    }
    if (f->kind == 4) o = (o + 7) & ~7u;
    if (o > rowsz) return emit(cur, o) - 4;
    return (i64)(base + o);
}

struct timerq { const u32 *heap; const u64 *when; u64 now, fired; void *lock; u32 armed, skew; u64 pad[4]; i32 count; };
u64 timer_next(struct timerq *q, i32 i, u32 right, u64 limit) {
    i32 c = 2 * i + 1;
    if (right) c++;
    u64 now = q->now;
    if (q->skew) {
        now += q->skew;
        if (now > limit) {
            log_event(70, now, limit);
            now = limit;
        }
    }
    u64 best = limit;
    if (c >= 0 && c < q->count) {
        u64 w = q->when[q->heap[c] * 8UL];
        if (w < best) best = w;
        if (w <= now) q->fired++;
    }
    if (best <= now) {
        q->armed = 0;
        notify(q->lock, c);
        return 0;
    }
    q->armed = 1;
    if (best - now > 1000000) {
        best = now + 1000000;
        log_event(71, best, c);
    }
    return best - now;
}

extern i64 *user_count;
struct user { u32 uid, role; u64 seen; const u8 *name; };
int user_touch(struct user *const *tab, i64 id, u64 stamp, u32 flags, void *audit) {
    if (flags & 0x10) {
        id -= 1000;
        if (id < 0) {
            report(audit, 80);
            return -1;
        }
    }
    if (stamp == 0) {
        log_event(80, (u64)id, flags);
        stamp = 1;
    }
    if (id < 0 || id >= *user_count) return -2;
    const struct user *u = tab[id];
    u32 role = u->role;
    if ((flags & 1) && role != 0) {
        notify(audit, role);
        return -3;
    }
    if ((flags & 2) && role > 3) return -4;
    if (flags & 4) {
        lock(audit);
        emit(audit, stamp);
        unlock(audit);
    }
    return (int)role;
}

struct ringbuf { u32 *slot; u64 *data; u32 head, tail, mask, lost; void *wait; u64 pad[4]; u32 last_slot; };
u64 ring_take(struct ringbuf *r, u32 n, u32 peek, void *who) {
    u32 at = r->head + n;
    if (r->head == r->tail) {
        if (peek) return 0;
        notify(r->wait, 1);
        return 0;
    }
    if (at & 0x80000000u) {
        r->lost++;
        at &= 0x7fffffff;
    }
    if (at > r->last_slot) {
        r->lost++;
        report(who, 90);
        return ~0UL;
    }
    u64 v = r->data[r->slot[at]];
    if (!peek) {
        r->head = (at + 1) & r->mask;
        if (v & 1) {
            release(who);
            v >>= 1;
        }
    }
    if (r->head == r->tail) notify(r->wait, 2);
    return v;
}

struct cfgent { u32 key, type; u64 val; };
struct config { struct cfgent **ent; const u32 *alias; u64 gen; u32 frozen, lookups; void *lock; u64 pad[4]; u64 last_ent; };
u64 config_get(struct config *c, u64 id, u64 dflt, u32 want) {
    c->lookups++;
    if (id >= 0x1000) {
        id -= 0x1000;
        if (c->frozen) {
            log_event(100, id, want);
            return dflt;
        }
    }
    if (id == 7) return dflt;
    if (want > 4) {
        report(c, 100);
        return dflt;
    }
    if (id > c->last_ent) return dflt;
    const struct cfgent *e = c->ent[id];
    u64 v = e->val;
    if (e->type != want) {
        notify(c, e->type);
        return dflt;
    }
    if (want == 1) v = v != 0;
    else if (want == 2) v = (v << 48) >> 48;
    if (v == dflt) return v;
    c->gen++;
    emit(c->lock, v);
    return v;
}

u32 utf8_fold(const u8 *s, const i64 *n, i64 i, const u32 *fold, u32 mode, void *out) {
    u32 acc = 0;
    if (mode & 1) {
        if (i & 1) {
            log_event(110, (u64)i, mode);
            return 0;
        }
        i >>= 1;
    }
    if (mode & 2) i += 2;
    if (i < 0 || i >= *n) goto done;
    u32 c = s[i];
    u32 f = fold[c * 16];
    acc = f;
    if (f > 0x7f) {
        acc = 0xc0 | (f >> 6);
        emit(out, acc);
        acc = 0x80 | (f & 0x3f);
    }
    if (mode & 4) acc ^= 0x20;
    emit(out, acc);
done:
    if (acc == 0) report(out, 110);
    return acc;
}

/* ================= a longer preamble, the use comes late ================= */

struct stream { const u8 *in; u64 *freq; u64 bits; u32 nbits, state; u64 total; void *err; u64 pad[3]; u64 end; };
u64 huff_count(struct stream *s, u64 at, u32 skip, u32 mode) {
    u32 nb = s->nbits;
    u64 bits = s->bits;
    if (s->state == 0) {
        s->state = 1;
        s->total = 0;
    }
    if (mode > 3) {
        report(s->err, 1);
        return 0;
    }
    if (nb < skip) {
        nb += 8;
        bits <<= 8;
        if (nb < skip) {
            notify(s->err, nb);
            return 0;
        }
    }
    nb -= skip;
    bits >>= skip & 63;
    s->nbits = nb;
    s->bits = bits;
    if (mode == 2) at += bits & 3;
    s->total++;
    if (at >= s->end) return report(s->err, 2);
    return ++s->freq[s->in[at] * 8UL];
}

struct acct { u32 plan, flags; u64 balance; };
struct bank { const u32 *link; struct acct *acct; u64 fee, taken; u32 closed, tries; void *log; u64 pad[4]; u32 last_link; };
i64 bank_quote(struct bank *b, u32 id, i64 amount, u32 rate, u32 opts) {
    if (b->closed) {
        log_event(120, id, 0);
        return -1;
    }
    if (amount <= 0) return -2;
    i64 fee = amount * rate / 10000;
    if (fee < 5) fee = 5;
    if (opts & 1) fee += 10;
    if (opts & 2) {
        fee -= fee >> 2;
        b->tries++;
    }
    if (fee > 5000) {
        notify(b->log, id);
        fee = 5000;
    }
    b->fee += (u64)fee;
    if (opts & 4) id ^= 1;
    if (id > b->last_link) {
        report(b->log, 120);
        return -3;
    }
    u64 have = b->acct[b->link[id] * 4UL].balance;
    return (i64)have - amount - fee;
}

u32 crc_block(const u8 *p, const u64 *last, const u32 *tab, u64 from, u32 crc, u32 rounds) {
    crc = ~crc;
    if (rounds > 8) {
        report(tab, 8);
        rounds = 8;
    }
    for (u32 k = 0; k < rounds; k++) {
        if (crc & 1) crc = (crc >> 1) ^ 0xedb88320u;
        else crc >>= 1;
    }
    if (from & 0x8000000000000000UL) {
        log_event(130, from, crc);
        return 0;
    }
    if (from <= *last) crc = tab[p[from] * 16] ^ (crc >> 8);
    return ~crc;
}

struct perm { u16 *group; u64 *rights; u64 checks, denied; u32 audit, root; void *log; u64 pad[4]; u32 last_user; };
int perm_check(struct perm *a, u32 user, u64 want, u32 via, u32 depth) {
    if (depth > 8) {
        report(a, 140);
        return 0;
    }
    a->checks++;
    if (want == 0) return 1;
    if (user == a->root) {
        if (a->audit) log_event(140, user, want);
        return 1;
    }
    if (via) {
        u32 t = user;
        while (t > 1000) t -= 1000;
        user = t;
        want |= 1UL << (via & 31);
    }
    if (a->audit > 1) {
        emit(a->log, user);
        a->audit--;
    }
    u64 have = 0;
    if (user <= a->last_user) have = a->rights[a->group[user] * 8UL];
    if ((have & want) == want) return 1;
    a->denied++;
    return 0;
}

struct matrix { const u32 *rowp; const u64 *val; u32 *mark; u64 flops; u32 sym, pad0; void *ws; u64 pad[4]; i32 nrow; };
u64 sparse_entry(struct matrix *m, i32 r, i32 c, u64 scale, u32 op) {
    if (m->sym && c > r) {
        i32 t = r;
        r = c;
        c = t;
    }
    if (op == 3) {
        grow(m->ws, (u64)r);
        return 0;
    }
    if (op == 1) scale = 0 - scale;
    if (op == 2 && scale == 0) {
        report(m, 150);
        return 0;
    }
    u64 k = 1;
    for (i32 e = c & 7; e; e--) k = k * scale + 1;
    m->flops += 2UL * (u32)(c & 7);
    if (r < 0 || r >= m->nrow) {
        log_event(150, (u64)r, (u64)c);
        return 0;
    }
    return m->val[m->rowp[r]] * k;
}

extern i32 max_fd;
struct filp { u32 mode, refs; u64 pos; };
i64 file_seek_check(struct filp *const *fds, i32 fd, i64 off, u32 whence, u32 flags, void *task) {
    if (whence > 2) {
        report(task, 22);
        return -22;
    }
    if (whence == 0 && off < 0) return -22;
    if (flags & 1) {
        off &= ~511L;
        if (off == 0) {
            log_event(160, (u64)fd, flags);
            return 0;
        }
    }
    if (flags & 2) off += 4096;
    if (flags & 8) fd -= 3;
    if (fd < 0) {
        notify(task, 9);
        return -9;
    }
    if (fd >= max_fd) return -9;
    const struct filp *f = fds[fd];
    if (whence == 1) return (i64)f->pos + off;
    return off + f->mode;
}

struct trie { const u16 *l1; const u8 *l2; u64 looked; u32 nocase, bias; void *stats; u64 pad[5]; u32 last_l1; };
int trie_class(struct trie *t, u32 cp, u32 flags, void *ctx) {
    t->looked++;
    if (cp > 0x10ffff) {
        report(ctx, 170);
        return -1;
    }
    if (cp < 128 && !(flags & 1)) {
        if (cp == '\n' || cp == '\r') return 2;
        if (cp < 32) return 1;
    }
    if (t->nocase && cp >= 'A' && cp <= 'Z') cp += 32;
    if (flags & 2) {
        if (cp & 1) {
            notify(ctx, cp);
            return 0;
        }
        cp += t->bias;
    }
    u32 hi = cp >> 6;
    if (hi > t->last_l1) {
        log_event(170, cp, hi);
        return 0;
    }
    return t->l2[t->l1[hi] * 64UL + (cp & 63)];
}

struct seg { u64 base, limit; u32 attr, dpl; };
u64 seg_load(const struct seg *s, const u64 *lim, u64 va, u32 cpl, u32 write, u64 *fault, void *cpu) {
    *fault = 0;
    u32 attr = s->attr;
    if (cpl > 3) {
        report(cpu, 180);
        return 0;
    }
    if (write && !(attr & 2)) {
        *fault = 13;
        notify(cpu, 13);
        return 0;
    }
    if (s->dpl < cpl) {
        *fault = 14;
        log_event(180, va, cpl);
        return 0;
    }
    if (attr & 4) va = va * 2;
    if (attr & 8) va += 16;
    if (va >= *lim) {
        *fault = 12;
        return 0;
    }
    u64 *pte = *(u64 **)(s->base + va * 8);
    return *pte & ~1UL;
}

struct sample { u32 kind, n; };
struct prof { const u8 *bucket; u64 *hist; u64 lost, taken; u32 on, period; void *out; u64 pad[4]; u64 nbucket; };
int prof_record(struct prof *p, u64 pc, u64 base, u32 weight) {
    if (!p->on) return 0;
    if (pc < base) {
        p->lost++;
        log_event(190, pc, base);
        return -1;
    }
    u64 off = pc - base;
    off >>= 2;
    if (weight == 0) weight = 1;
    if (weight > p->period) {
        weight = p->period;
        p->lost++;
        if (p->lost > 100) {
            report(p->out, 190);
            p->lost = 0;
        }
    }
    p->taken += weight;
    if (off >= p->nbucket) {
        p->lost++;
        return -2;
    }
    p->hist[p->bucket[off] * 8UL] += weight;
    return 1;
}

/* ================= several jobs in one function, work on both sides ================= */

struct msg { u16 op, sub; u32 len, idx; u64 arg; };
struct dev { u32 state, irqs; u64 *shadow; u64 **reg; void *lock; u64 errs, ops; u64 pad[4]; u32 nregs; };
i64 dev_ioctl(struct dev *d, const struct msg *m, u64 *out) {
    if (m->len < 16) return -22;
    if (d->state != 1) {
        d->errs++;
        report(d, 19);
        return -19;
    }
    if (m->op == 2) {
        lock(d->lock);
        d->irqs = 0;
        unlock(d->lock);
        return 0;
    }
    if (m->op > 4) {
        log_event(200, m->op, m->sub);
        return -25;
    }
    u32 i = m->idx;
    if (i >= d->nregs) {
        d->errs++;
        return -14;
    }
    u64 *r = d->reg[i];
    u64 v = *r;
    if (m->op == 3) v |= m->arg;
    if (m->op == 4) v &= ~m->arg;
    d->ops++;
    *out = v;
    if (v & 0x80) {
        d->irqs++;
        notify(d, i);
    }
    return 0;
}

struct sect { u32 name, type; u64 off, size; };
struct elf { struct sect *sec; const u32 *str; u64 fsize; u32 cls, shstr; void *err; u64 pad[5]; u32 last_sec; };
i64 elf_section(struct elf *e, u32 i, u32 type, u64 *size) {
    u64 end = 0;
    *size = 0;
    if (e->cls != 2) {
        if (e->cls != 1) {
            report(e->err, 210);
            return -1;
        }
        type &= 0xffff;
    }
    if (i == 0) i = e->shstr;
    if (i > e->last_sec) {
        log_event(210, i, type);
        return -2;
    }
    struct sect *s = &e->sec[i];
    u32 h = e->str[s->type * 8];
    if (type && h != type) return -3;
    end = s->off + s->size;
    if (end < s->off || end > e->fsize) {
        report(e->err, 211);
        return -4;
    }
    *size = s->size;
    if (s->size & 7) notify(e->err, i);
    return (i64)s->off;
}

struct entry { u64 key; u32 next, uses; };
struct hmap { u32 *head; struct entry *ent; u64 probes, seed; u32 mask, resizing; void *mem; u64 pad[4]; u32 nhead; };
u64 hmap_find(struct hmap *h, u64 key, u32 hint, u32 create) {
    if (h->resizing) {
        h->resizing--;
        grow(h->mem, h->mask);
    }
    u64 x = key ^ h->seed;
    x ^= x >> 33;
    x *= 31;
    u32 b = hint ? hint : (u32)x & h->mask;
    h->probes++;
    if (b >= h->nhead) {
        report(h, 220);
        return 0;
    }
    struct entry *e = &h->ent[h->head[b] * 4UL];
    if (e->key == key) {
        e->uses++;
        return e->uses;
    }
    if (e->next == 0) {
        if (!create) return 0;
        e->key = key;
        notify(h, b);
        return 1;
    }
    log_event(220, key, b);
    return e->next;
}

struct frame { u64 *slot; u64 ip; u32 depth, flags; };
struct obj { u32 tag, len; u64 v; };
struct vm { struct obj **konst; u64 *sp; u64 steps, fuel; u32 gc, trap; void *heap; u64 pad[4]; u32 last_konst; };
u64 vm_push_const(struct vm *vm, struct frame *f, u32 k) {
    if (vm->fuel == 0) {
        vm->trap = 1;
        return 0;
    }
    vm->fuel--;
    vm->steps++;
    if (vm->gc) {
        grow(vm->heap, 0);
        vm->gc = 0;
    }
    if (f->flags & 1) k += f->depth;
    if (k > vm->last_konst) {
        vm->trap = 2;
        report(vm, 230);
        return 0;
    }
    struct obj *o = vm->konst[k];
    u32 tag = o->tag;
    u64 v = o->v;
    if (tag == 5) v = o->len;
    f->ip += 2;
    f->slot[0] = v;
    if (tag > 9) {
        notify(vm, tag);
        log_event(230, k, tag);
    }
    return v;
}

struct dns { const u8 *name; const u16 *lab; u64 queries, trunc; u32 ttl, flags; void *cache; u64 pad[4]; u64 last_pos; };
u32 dns_label(struct dns *d, u64 at, u32 hops, u32 type) {
    u32 h = type * 257;
    if (hops > 5) {
        report(d, 240);
        return 0;
    }
    if (type == 28) h ^= 6;
    else if (type == 1) h ^= 4;
    d->queries++;
    if (at > d->last_pos) {
        d->trunc++;
        return 0;
    }
    u32 l = d->lab[d->name[at] * 32];
    h = h * 33 + l;
    if (l >= 0xc0) {
        h ^= hops;
        notify(d->cache, l);
    }
    for (u32 i = 0; i < (l & 7); i++) h = h * 33 ^ (h >> 7);
    if (d->ttl < 60) {
        d->ttl = 60;
        emit(d->cache, h);
    }
    return h;
}

struct alloc { const u8 *cls; const u32 *size; u64 live, peak; u32 fails, tag; void *arena; u64 pad[4]; u64 last_cls; };
u64 alloc_round(struct alloc *a, u64 want, u32 align, u32 flags) {
    if (align & (align - 1)) {
        report(a, 250);
        return 0;
    }
    if (want == 0) want = 1;
    if (flags & 1) want += 16;
    u64 c = (want + 7) >> 3;
    u64 got = want;
    if (c <= a->last_cls) {
        got = a->size[a->cls[c] * 16];
    } else {
        got = (want + 4095) & ~4095UL;
        a->fails++;
    }
    if (align > 16 && (got & (align - 1))) got = (got | (align - 1)) + 1;
    a->live += got;
    if (a->live > a->peak) {
        a->peak = a->live;
        if (flags & 2) emit(a->arena, a->peak);
    }
    if (grow(a->arena, got)) {
        a->live -= got;
        return 0;
    }
    return got;
}

struct pathtab { const u32 *start; const u8 *text; u64 walked; u32 cwd, links; void *ns; u64 pad[5]; u32 last_comp; };
int path_step(struct pathtab *p, u32 comp, u32 follow, u64 *hash) {
    u64 h = *hash;
    if (h == 0) h = 5381;
    if (follow) {
        if (++p->links > 40) {
            report(p->ns, 40);
            return -40;
        }
    }
    if (comp == 0xffff) comp = p->cwd;
    if (comp > p->last_comp) {
        log_event(260, comp, follow);
        return -2;
    }
    u8 first = p->text[p->start[comp]];
    p->walked++;
    if (first == '/') {
        *hash = 5381;
        return 1;
    }
    if (first == '.') {
        notify(p->ns, comp);
        return 2;
    }
    h = h * 33 + first;
    h ^= h >> 17;
    *hash = h;
    return 0;
}

struct cred { u32 uid, caps; };
struct sess { u64 id; struct cred *cred; u32 state, idle; };
struct sesstab { struct sess **s; u64 active, reaped; u32 limit, strict; void *lock; void *log; u64 pad[4]; u32 last_sess; };
int session_ping(struct sesstab *t, u64 token, u32 now, u32 *caps) {
    u32 i = (u32)token & 0xffff;
    u32 sum = (u32)(token >> 16) & 0xff;
    if (t->strict && sum == 0) {
        log_event(270, token, now);
        return -1;
    }
    if (now == 0) return -2;
    if (i > t->last_sess) {
        *caps = 0;
        t->reaped++;
        if (t->reaped > t->limit) notify(t->log, 1);
        return -3;
    }
    struct sess *s = t->s[i];
    u32 st = s->state;
    if (st == 0) return -4;
    u32 idle = now - s->idle;
    s->idle = now;
    *caps = st;
    if (idle > 3600) {
        s->state = 0;
        t->active--;
        lock(t->lock);
        release(s);
        unlock(t->lock);
        return -5;
    }
    return (int)(idle >> 2);
}

struct audio { const i32 *step; const u8 *idx; i64 pred; i32 index, last; u32 under, chans; void *dev; u64 pad[4]; i32 nidx; };
i32 adpcm_step(struct audio *a, i32 pos, u32 nib, i32 vol) {
    i32 diff = 0;
    if (a->chans > 2) {
        report(a, 280);
        return 0;
    }
    if (a->chans == 2) pos = pos * 2 + 1;
    if (pos >= 0 && pos < a->nidx) {
        i32 st = a->step[a->idx[pos] * 16];
        diff = st >> 3;
        if (nib & 1) diff += st >> 2;
        if (nib & 2) diff += st >> 1;
        if (nib & 4) diff += st;
        if (nib & 8) diff = -diff;
    } else {
        a->under++;
        notify(a->dev, a->under);
    }
    i64 p = a->pred + diff;
    if (p > 32767) p = 32767;
    else if (p < -32768) p = -32768;
    a->pred = p;
    a->last = (i32)p * vol >> 8;
    emit(a->dev, (u64)a->last);
    return a->last;
}

struct index { const u32 *post; const u64 *doc; u64 scanned, best; u32 k, stale; void *seg; u64 pad[4]; u64 last_post; };
u64 index_score(struct index *x, u64 p, u32 tf, u32 boost, u64 floor) {
    u64 w = tf * 10UL + boost;
    if (x->stale) {
        log_event(290, p, tf);
        return 0;
    }
    if (tf > 255) tf = 255;
    while (tf > 1) {
        w += 3;
        tf >>= 1;
    }
    x->scanned++;
    if (p > x->last_post) {
        report(x->seg, 290);
        return floor;
    }
    u64 len = x->doc[x->post[p]];
    if (len > 1000) w >>= 1;
    else if (len > 100) w -= w >> 2;
    if (w < floor) return floor;
    if (w > x->best) {
        x->best = w;
        emit(x->seg, p);
        x->k++;
    }
    return w;
}

struct regs { u64 r[8]; };
struct vcpu { struct regs *regs; u64 **msr; u64 exits, injected; u32 mode, nested; void *trace; u64 pad[4]; i32 nmsr; };
int vcpu_rdmsr(struct vcpu *v, i32 msr, u64 *val, u32 host) {
    v->exits++;
    if (v->mode == 0) {
        v->injected++;
        return 1;
    }
    if (v->nested && !host) {
        log_event(300, (u64)msr, v->nested);
        return 2;
    }
    if (msr >= 0xc000) msr -= 0xc000 - 128;
    if (msr < 0 || msr >= v->nmsr) {
        v->injected++;
        report(v, 300);
        return 1;
    }
    u64 *cell = v->msr[msr];
    u64 x = *cell;
    if (!host && (x & 0x100)) x &= ~0x100UL;
    *val = x;
    v->regs->r[0] = (u32)x;
    v->regs->r[2] = x >> 32;
    if (v->trace) emit(v->trace, x);
    return 0;
}
