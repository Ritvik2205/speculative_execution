import sys, collections, numpy as np
sys.path.insert(0,'.')
from v58.build import load, OUT
from v58.gate import rules, numeric, ops, bal
tr=load(OUT/'train.jsonl')          # train only: the held-out part stays unread
def cv(rows,k=5):
    cl=sorted({r['cluster'] for r in rows}); rng=np.random.default_rng(0); rng.shuffle(cl)
    f={c:i%k for i,c in enumerate(cl)}; acc=collections.defaultdict(list)
    for i in range(k):
        for n,v in rules([r for r in rows if f[r['cluster']]!=i],[r for r in rows if f[r['cluster']]==i]).items():
            acc['best opcode' if 'opcode' in n else n].append((v, n))
    return {n:(round(float(np.mean([a for a,_ in v])),3), sorted({b[13:-1] for _,b in v}) if n=='best opcode' else '') for n,v in acc.items()}
A=[r for r in tr if r['stratum']=='authored' and r.get('core')]
C=[r for r in tr if r['stratum']=='compiled']
T=[r for r in tr if r['stratum'] in('template','revizor') and r.get('core')]
print('authored core cv',cv(A))
g=collections.defaultdict(list)
for r in A:
    n=numeric(r)
    if n['fence present']: g[r['label'],r['kind']].append((n['first fence position'],n['number of fences']))
for k,v in sorted(g.items()): print(k,len(v),np.percentile([a for a,_ in v],[10,50,90]).round(2),collections.Counter(b for _,b in v))
print('pooled cv',cv(T+A+C))
print('authored core + compiled cv',cv(A+C))
def sh(rows,o): return round(float(np.mean([o in ops(r) for r in rows])),2)
for o in ('pushq','xorq','callq','popq','lfence'):
    print(o,{n:sh(q,o) for n,q in (('auth LEAK',[r for r in A if r['label']=='LEAK']),('gen LEAK',[r for r in T if r['label']=='LEAK']),('gen SAFE',[r for r in T if r['label']=='SAFE']),('comp',C),('lookalike',[r for r in C if 'lookalike' in r['kind']]))})
for n,q in (('auth',A),('gen',T),('comp',C)):
    x=[numeric(r) for r in q]; print(n,len(q),{k:np.percentile([a[k] for a in x],[10,50,90]).round(1).tolist() for k in ('length','labels','jumps')})
