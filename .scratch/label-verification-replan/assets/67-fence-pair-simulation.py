import sys, runpy, collections, io, contextlib
b=io.StringIO()
with contextlib.redirect_stdout(b): d=runpy.run_path('.scratch/label-verification-replan/assets/67-gate-diagnosis.py')
A,cv=d['A'],d['cv']
print([ (r['id'],r['kind'],r.get('source')) for r in A[:9]])
fam=collections.defaultdict(dict)
for r in A: fam[r['id'].rsplit('/',1)[0]][r['kind']]=r
print(len(fam), collections.Counter(len(v) for v in fam.values()))
def slot(body,v):
    i=next(i for i,l in enumerate(v) if 'lfence' in l)
    return i if v[:i]+v[i+1:]==body else None
bad=0; new=[]
PAIR={'LEAK':[('fence_entry','fence_post'),('fence_load','fence_post'),('fence_entry','fence_load')],
      'SAFE':[('fence_entry','fence_mid'),('fence_mid','fence_post'),('fence_load','fence_pre')]}
for f,v in fam.items():
    if 'body' not in v: continue
    B=v['body']['text']; s={}
    for k in ('fence_entry','fence_load','fence_pre','fence_mid','fence_post'):
        if k in v:
            s[k]=slot(B,v[k]['text']); bad+=s[k] is None
    for lab,ps in PAIR.items():
        for p in ps:
            if any(s.get(k) is None for k in p): continue
            t=list(B)
            for i in sorted((s[k] for k in p),reverse=True): t.insert(i,'\tlfence')
            new.append(dict(v['body'],text=t,label=lab,kind='+'.join(p)))
print('unaligned',bad,'new',collections.Counter((r['label'],r['kind']) for r in new))
show=lambda n,q:print(n,len(q),collections.Counter(r['label'] for r in q),{k:x[0] for k,x in cv(q).items()})
show('now',A); show('all + pairs',A+new)
nof=[r for r in A if 'fence' not in r['kind'] and r['kind']!='twin']
show('no single fences + pairs',nof+new)
