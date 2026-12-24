"""Linear text scan of one row (from the ticket-66 audit): which ingredients it shows. Estimates, not labels."""
import re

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
