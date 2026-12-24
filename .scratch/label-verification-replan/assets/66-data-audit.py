#!/usr/bin/env python3
"""Training-data audit, 2026-12-24 (ticket 66). Reads the data only; no model is trained.

    python3 .scratch/label-verification-replan/assets/66-data-audit.py

`feats` is a linear scan over one row's text: "chain" = a value read from memory (not a plain stack slot) feeds
the address of a later access; "gated" = the same with a conditional jump before the first read. It does not
follow jumps and misses indexes hidden in symbol displacements, so its shares are estimates; samples were read by hand.
"""
import json,collections,re,sys

R64={}
for a in 'abcd':
    for n in (f'r{a}x',f'e{a}x',f'{a}x',f'{a}l',f'{a}h'): R64[n]=f'r{a}x'
for b in ('si','di','bp','sp'):
    for n in ('r'+b,'e'+b,b,b+'l'): R64[n]='r'+b
for i in range(8,16):
    for s in ('','d','w','b'): R64[f'r{i}{s}']=f'r{i}'
def clean(l): return re.sub(r'\s*(#|//|;).*$','',l).strip()
def split_ops(s):
    out,d,c=[],0,''
    for ch in s:
        if ch=='(' : d+=1
        if ch==')' : d-=1
        if ch==',' and d==0: out.append(c.strip()); c=''
        else: c+=ch
    if c.strip(): out.append(c.strip())
    return out
regs=lambda s:{R64[x] for x in re.findall(r'%(\w+)',s) if x in R64}
def feats(seq):
    """linear scan. chain: load A -> address of later mem access depends on A. gated: a conditional jump precedes A."""
    f=dict(cjmp=0,ind=0,ret=0,load=0,store=0,fence=0,timer=0,flush=0,chain=0,gated=0,idxgated=0,stld=0,call=0,n=0)
    T=set(); G=set(); I=set(); seenj=False; seenst=False; SL=set()
    for l in seq:
        l=clean(l)
        if not l or l.endswith(':') or l[0]=='.': continue
        p=l.split(None,1); o=p[0].lower(); a=p[1] if len(p)>1 else ''
        if o in('rep','repz','lock','notrack','bnd') and a: p=a.split(None,1); o=p[0]; a=p[1] if len(p)>1 else ''
        f['n']+=1; A=split_ops(a)
        if o[0]=='j':
            if '*' in a: f['ind']=1
            elif not o.startswith('jmp'): f['cjmp']=1; seenj=True
            continue
        if o.startswith('call'):
            f['call']=1
            if '*' in a: f['ind']=1
            T-={'rax','rcx','rdx','rsi','rdi','r8','r9','r10','r11'}; G&=T; I&=T; SL&=T; continue
        if o.startswith('ret'): f['ret']=1; continue
        if 'fence' in o: f['fence']=1; continue
        if o.startswith('rdtsc'): f['timer']=1; T-={'rax','rdx'}; continue
        if o.startswith('clflush'): f['flush']=1; continue
        if not A: continue
        dst=A[-1]; src=A[:-1]; islea=o.startswith('lea'); rmw=not o.startswith(('mov','lea','cmov','pop','set')); cmp=o.startswith(('cmp','test'))
        mem=[x for x in A if '(' in x]
        ra=set().union(*[regs(x[x.index('('):]) for x in mem]) if mem and not islea else set()
        if ra&T: f['chain']=1
        if ra&G: f['gated']=1
        if ra&I: f['idxgated']=1
        if ra&SL: f['stld']=1
        isload=(not islea) and any('(' in x for x in src) or (cmp and mem)
        if isload: f['load']=1
        if '(' in dst and not islea and not cmp: f['store']=1; seenst=True
        if '(' in dst or cmp or o.startswith('push'): continue
        d=regs(dst)
        if not d: continue
        sr=set().union(set(),*[regs(x) for x in src]) if src else set()
        stack=isload and mem and regs(mem[0][mem[0].index('('):])<= {'rsp','rbp'} and mem[0].count(',')==0
        def upd(X,new):
            t=new or (not isload and bool(sr&X)) or ((rmw or o.startswith('cmov')) and bool(d&X)) or (isload and bool(ra&X))
            if t: X|=d
            elif not (o in('andl','andq')and False): X-=d
        upd(T,isload and not stack); upd(G,isload and not stack and seenj)
        upd(I,isload and not stack and seenj and len(ra)>=2); upd(SL,isload and seenst)
    return f
from pathlib import Path
B = str(Path(__file__).resolve().parents[3]) + '/'
load = lambda f: [json.loads(l) for l in open(B + f)]
hw = lambda r: 'revizor' in str(r.get('src', ''))
lines = lambda r: [clean(l) for l in r['sequence'] if clean(l)]
ins = lambda r: [l for l in lines(r) if not l.endswith(':')]
pct = lambda S, g: 100 * sum(bool(g(r)) for r in S) / max(1, len(S))
ARM = re.compile(r'^(dsb|isb|dmb|mrs|msr|blr|br|dc|ic|ldr|str|adrp|cbz|cbnz|stp|ldp|csdb)\b')

def main():
    R = load('v57/data/v57_leak_train.jsonl') + load('v57/data/v57_leak_test.jsonl')
    P = load('eval/pairs/data/v2/gine_train_pairs.jsonl')
    for r in R + P: r['f'] = feats(r['sequence'])
    syn, rev, safe = [r for r in R if r['label'] == 'LEAK' and not hw(r)], [r for r in R if hw(r)], [r for r in R if r['label'] == 'SAFE']
    pl, ps = [r for r in P if r['label'] == 'LEAK'], [r for r in P if r['label'] == 'SAFE']
    T = {'fence': lambda r: r['f']['fence'], 'timer or flush': lambda r: r['f']['timer'] or r['f']['flush'],
         'contains ret': lambda r: r['f']['ret'], 'clang-style label (LBB)': lambda r: re.search(r'(?<!\.)\bL?LBB\d|\.LBB\d', ' '.join(r['sequence'])),
         'macOS symbol (@GOTPCREL(%rip) with leading _)': lambda r: re.search(r'\b_+\w+@GOTPCREL', ' '.join(r['sequence'])),
         '%r14 sandbox address': lambda r: '(%r14' in ' '.join(r['sequence']),
         'dependent access (chain)': lambda r: r['f']['chain'], 'chain behind a conditional jump': lambda r: r['f']['gated'],
         'has a direct jump': lambda r: any(l[0] == 'j' and '*' not in l for l in ins(r)),
         'keeps any label definition': lambda r: any(l.endswith(':') for l in lines(r)),
         'ARM instruction in an x86 row': lambda r: any(ARM.match(l) for l in ins(r))}
    print(f"{'v57 train+test, % of rows':48}{'LEAK corpus':>12}{'LEAK Revizor':>13}{'SAFE':>8}{'pairs LEAK':>11}{'pairs SAFE':>11}")
    print(f"{'rows':48}{len(syn):12}{len(rev):13}{len(safe):8}{len(pl):11}{len(ps):11}")
    for k, g in T.items(): print(f'{k:48}{pct(syn, g):12.0f}{pct(rev, g):13.0f}{pct(safe, g):8.0f}{pct(pl, g):11.0f}{pct(ps, g):11.0f}')
    print('ARM-in-x86 rows', sum(any(ARM.match(l) for l in ins(r)) for r in syn))
    rule = lambda r: T['fence'](r) or T['timer or flush'](r) or T['%r14 sandbox address'](r) or T['clang-style label (LBB)'](r)
    a, b = pct(syn + rev, rule), pct(safe, rule)
    print(f'rule "fence, timer, flush, %r14 or clang label": flags {a:.1f}% of LEAK, {b:.1f}% of SAFE, balanced {(a + 100 - b) / 2:.1f}')
    H = load('eval/data/revizor_hwlabel_trainpool.jsonl'); sb = [h for h in H if h['label'] == 'BENIGN']
    print('hardware-labelled safe rows not in v57:', len(sb), 'from', len({re.sub(r'(violation-\d+-\d+).*', r'\1', h['group']) for h in sb}), 'programs')
    print('SAFE packages', len({r['group'] for r in safe}), collections.Counter(str(r.get('compiler')) for r in safe))
    for f in ('v54/data/v54_train.jsonl', 'v55/data/v55_train.jsonl'):
        D = load(f); bn = [r for r in D if r['label'] == 'BENIGN']; at = [r for r in D if r['label'] != 'BENIGN']
        fe = lambda r: re.search(r'\b(\w?fence|dsb|isb|dmb|csdb)\b', ' '.join(r['sequence']))
        print(f, 'benign', len(bn), 'x86 benign', sum(r['arch'] == 'x86_64' for r in bn), '| fence % benign/attack', round(pct(bn, fe)), round(pct(at, fe)),
              '| label definitions kept %', round(pct(D, T['keeps any label definition'])))

if __name__ == '__main__':
    main()
