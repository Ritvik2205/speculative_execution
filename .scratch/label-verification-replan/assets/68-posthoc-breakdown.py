import sys,collections,numpy as np
sys.path.insert(0,'.')
from v58.detect import report as R, data as D
late_n=D.REAL[1]; early_n=D.REAL[0]
P=D.real_pairs(early_n)
S={a:[R.scores(R.RUNS/f"v58_{a}_s{s}/scores_real.jsonl") for s in D.SEEDS] for a in R.ARMS}
k=lambda p,s:f"{early_n}/{p[s+'_id']}"
F=[p for p in P if p['kind'] in('late','early')]
def acc(sc,q): return np.mean([R.outcome(sc[k(p,'leak')],sc[k(p,'safe')]) for p in q])
def bal(sc,q): return np.mean([acc(sc,[p for p in q if p['kind']==v]) for v in('late','early') if any(p['kind']==v for p in q)])
for a in S:
    print(a,'per seed bal',[round(bal(x,F),3) for x in S[a]])
    for n,f in(('sqlite',lambda b:'sqlite' in b),('other',lambda b:'sqlite' not in b)):
        q=[p for p in F if f(p['base'])]
        print('  ',n,len({p['base'] for p in q}),'fns',{v:(sum(p['kind']==v for p in q),round(np.mean([acc(x,[p for p in q if p['kind']==v]) for x in S[a]]),3)) for v in('late','early')})
print('primary per function (late, early)')
for b in sorted({p['base'] for p in F}):
    print('  ',b[:60],[round(np.mean([acc(x,[p for p in F if p['base']==b and p['kind']==v]) for x in S['graph']]),2) if any(p['base']==b and p['kind']==v for p in F) else None for v in('late','early')])
q=[p for p in P if p['kind']=='parent']
print('parent ids',[(p['leak_id'].split('/')[-1],p['safe_id'].split('/')[-1]) for p in q[:4]])
for n in ('leak','safe'): print(n,'median primary score, parent view',np.median([x[k(p,n)] for x in S['graph'] for p in q]).round(3))
for n in ('leak','safe'): print(n,'median primary score, fence pairs',np.median([x[k(p,n)] for x in S['graph'] for p in F]).round(3))
