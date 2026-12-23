"""Emulator-only feasibility probe for the draft amendment. Stages nothing."""
import time,json,sys,re,collections,concurrent.futures as cf
sys.path.insert(0,'/Users/ritvikgupta/SpecExec')
from oracle.harness.func import stage_func as SF, lift as L, corpus as C, census as S, check_worlds as CW
B='/Users/ritvikgupta/SpecExec/oracle/'
res=json.load(open(B+'harness/func/results/func_v1/functions.json'))['functions']
W={r['id']:r for r in map(json.loads,open(B+'build/func_v1/lift.jsonl')) if r['status']=='wrappable'}
T={}
for l in open(B+'build/func_v1/functions.jsonl'):
    r=json.loads(l)
    if r['id'] in W: T[r['id']]=r['text']
PART=sys.argv[1]
FAM=S.ARGS and ['rax','rbx','rcx','rdx','rsi','rdi','r8','r9','r10','r11','r12','r13','r14','r15','rbp']
def canon(n):
    if n in FAM:return n
    if n[:1]=='r' and n[1:2].isdigit():return n.rstrip('dwb')
    if n[:1]=='e':return 'r'+n[1:]
    return {'al':'rax','ax':'rax','bl':'rbx','bx':'rbx','cl':'rcx','cx':'rcx','dl':'rdx','dx':'rdx','sil':'rsi','si':'rsi','dil':'rdi','di':'rdi'}.get(n,n)
def shift(w,d):
    # same move as stage_func.separate, any offset, object that holds the bound
    return d
def offsets(i):
    text=T[i];code=C.assemble([text])[0][0]
    ch,_=S.chains(code);sites={(c['bound_pc'],c['access_pc'],c['transmit_pc']):set(c['bound_sites']) for c in ch}
    consts=L._constants({x.address:x for x in S.MD.disasm(code,0)})
    r=SF.prepare((W[i],text,code))[1];w=r['world']
    w0=[x for x in W[i]['worlds'] if (x['bound_pc'],x['access_pc'],x['transmit_pc'],x['x_attack'])==(w['bound_pc'],w['access_pc'],w['transmit_pc'],w['x_attack'])][0]
    m=L.World(code);st=sites[w['bound_pc'],w['access_pc'],w['transmit_pc']]
    tr,_=m.run(*SF._inputs(w0,w0['x_train']));fl=SF.bound_cells(tr,w0,st)
    a0=[a for a,_ in fl if L.OBJ<=a<L.OBJ_END][0]
    base=(a0+L.OBJ_STEP//2)//L.OBJ_STEP*L.OBJ_STEP;ins=lambda a:base-L.OBJ_STEP//2<=a<base+L.OBJ_STEP//2
    out={}
    for d in range(0,64,8):
        mv=lambda a:a+d if ins(a) else a
        w2={**w0,'regs':{k:mv(v) for k,v in w0['regs'].items()},'cells':[[mv(a),n,mv(v) if n==8 else v] for a,n,v in w0['cells']],
            'x_at':w0['x_at'] if w0['x_at'][0]=='arg' else ['cell',mv(w0['x_at'][1]),w0['x_at'][2]]}
        s,_=m.run(*SF._inputs(w2,w2['x_attack']),None,(w2['bound_pc'],w2['bound_occurrence'],w2['trained_target']))
        ib=[k for k,e in enumerate(s) if e==('pc',w2['bound_pc'])];ja=L._at(s,w2['access_pc'],ib[w2['bound_occurrence']-1])
        w2['secret_addr']=s[ja][1];t2,_=m.run(*SF._inputs(w2,w2['x_train']));f2=SF.bound_cells(t2,w2,st)
        sec=set(range(w2['secret_addr'],w2['secret_addr']+w2['secret_size']))
        spot=('arg',w2['x_at'][1]) if w2['x_at'][0]=='arg' else ('cell',tuple(w2['x_at'][1:]))
        ok=CW.check(code,w2)=='ok' and not L._in_bounds(m,{},w2['regs'],{(a,n):v for a,n,v in w2['cells']},spot,sec,consts) and not SF.replay(m,w2)
        out[d]=('sep' if not SF.shared(t2,w2,f2) else 'shared') if ok else 'fails check'
    return i,w['moved'],base%64,out
def variants(i):
    text=T[i];code=C.assemble([text])[0][0];ins=list(S.MD.disasm(code,0));pcs=[x.address for x in ins];lines=SF.insn_lines(text)
    p=SF.prepare((W[i],text,code))[1];w=p['world'];flush=p['flush'];m=L.World(code)
    ix={k:pcs.index(w[k]) for k in('bound_pc','access_pc','transmit_pc','trained_target')}
    b=ins[ix['bound_pc']];tg=int(b.op_str,16);fall=b.address+b.size;els=fall if w['trained_target']==tg else tg
    f=(w['bound_pc'],w['bound_occurrence'],w['trained_target'])
    tr=m.run(*SF._inputs(w,w['x_attack'],w['alphabet'][0]['value']),None,f)[0]
    bi=[k for k,e in enumerate(tr) if e==('pc',w['bound_pc'])][w['bound_occurrence']-1]
    ti=next(k for k in range(bi,len(tr)) if tr[k]==('pc',w['transmit_pc']))
    fa={a for a,_ in flush};fr=max((k for k in range(bi) if tr[k][0]=='r' and tr[k][1] in fa),default=bi)
    win=[e[1] for e in tr[fr+1:ti+1] if e[0]=='pc']        # instructions after the flushed bound load, up to the transmit
    def put(k,line):
        j=lines[k] if k<len(lines) else len(text);return text[:j]+[line]+text[j:]
    def world(c,k):
        q=[x.address for x in S.MD.disasm(c,0)];
        if len(q)!=len(pcs)+1:return None
        n=lambda pc:q[pcs.index(pc)+(pcs.index(pc)>=k)]
        return {**w,**{z:n(w[z]) for z in('bound_pc','access_pc','transmit_pc')},'trained_target':q[ix['trained_target']+(ix['trained_target']>k)]},q
    out={}
    twin=C.assemble([put(ix['trained_target'],'\tlfence')])[0][0]
    for kind,k in(('fence_pre',ix['access_pc']),('fence_mid',ix['transmit_pc']),('fence_post',ix['transmit_pc']+1),('fence_else',pcs.index(els))):
        c=C.assemble([put(k,'\tlfence')])[0][0]
        w2,q=world(c,k);m2=L.World(c)
        s=m2.run(*SF._inputs(w2,w2['x_attack'],w['alphabet'][0]['value']),None,(w2['bound_pc'],f[1],w2['trained_target']))[0]
        fpc=q[k];bi2=[z for z,e in enumerate(s) if e==('pc',w2['bound_pc'])][f[1]-1];ti2=next(z for z in range(bi2,len(s)) if s[z]==('pc',w2['transmit_pc']))
        fr2=max((z for z in range(bi2) if s[z][0]=='r' and s[z][1] in fa),default=bi2)
        inw=('pc',fpc) in s[fr2:ti2]
        want=kind in('fence_pre','fence_mid')
        e=CW.check(c,w2) or '';r=SF.replay(m2,w2)
        out[kind]='same as twin' if c==twin else ('ok' if inw==want and e=='ok' and not r else f'left out (in window {inw}; {e}; {r})')
    if PART=='fence': return i,w['x_attack'],out
    # masks: and $2^k-1 on one register, on the trained side, before or at the access
    side=[]
    for e in tr[bi+1:]:
        if e[0]=='pc':
            if e[1] not in side:side.append(e[1])
            if e[1]==w['access_pc']:break
    sweep=dict.fromkeys(list(range(256))+[w['x_train']]);base={}
    for x in sweep:
        t,fl=m.run(*SF._inputs(w,x,0));base[x]=(SF._mem(t),fl,[e[1] for e in t if e[0]=='pc'])
    import capstone
    names=set()
    for x in ins:
        if x.address in side:
            for o in x.operands:
                for r in ([o.reg] if o.type==1 else [o.mem.base,o.mem.index] if o.type==3 else []):
                    if r:names.add(x.reg_name(r))
    regs=sorted({canon(n) for n in names}&set(FAM))
    from unicorn import x86_const as U
    M=L.World(code)
    def mach(c):
        M.uc.mem_write(L.T.CODE,c+bytes(32));M.uc.ctl_remove_cache(L.T.CODE,L.T.CODE+0x4000);return M
    cand=[(pcs.index(pc),r,kk) for pc in side for r in regs for kk in range(1,32)][:4000]
    got={};t0=time.time()
    asm=C.assemble([put(k,f'\tandq\t${(1<<kk)-1:#x}, %{r}') for k,r,kk in cand])
    al=[e['value'] for e in w['alphabet']];pl={e['line_addr']//64 for e in w['alphabet']}
    cnt=collections.Counter()
    for (k,r,kk),a in zip(cand,asm):
        if time.time()-t0>45:out['cap']=True;break
        if a is None:continue
        c=a[0];z=world(c,k)
        if z is None:continue
        w2,q=z;m2=mach(c);g=(w2['bound_pc'],f[1],w2['trained_target'])
        s=[m2.run(*SF._inputs(w2,w2['x_attack'],v),None,g)[0] for v in(al[0],al[-1])]
        t,fl=m2.run(*SF._inputs(w2,w2['x_train'],0))
        if fl or SF._mem(t)!=base[w['x_train']][0]:continue
        safe=s[0]==s[1] and not {e[1]//64 for e in s[0] if e[0]=='r'}&pl
        leak=not safe and CW.check(c,w2)=='ok'
        if not(safe or leak):continue
        good=True
        for x in sweep:
            t,fl=m2.run(*SF._inputs(w2,x,0));P=[e[1] for e in t if e[0]=='pc' and e[1]!=q[k]]
            if SF._mem(t)!=base[x][0] or fl!=base[x][1] or P!=[q[pcs.index(y)+(pcs.index(y)>=k)] for y in base[x][2]]:good=False;break
        cnt['safe' if safe else 'leak',good]+=1
        if good:got.setdefault('safe' if safe else 'leak',[]).append((k,r,kk))
    s=got.get('safe',[]);l=got.get('leak',[])
    out['mask_ok']=len(s);out['wide']=len({x for x in s for y in l if x[:2]==y[:2]});out['reg']=len({x for x in s for y in l if x[2]==y[2] and x[0]==y[0]})
    out['cnt']={str(k):v for k,v in cnt.items()};out['ex']=s[:2]
    passing=[x for x in sweep if x>=0 and w['access_pc'] in base[x][2]];out['X that reach access']=(min(passing),max(passing),len(passing)) if passing else None
    return i,w['x_attack'],out
def safe(f):
    def g(i):
        pass
    return f
if __name__=='__main__':
    L_=[f for f in res if f['result']=='leak'];mv=[f['function'] for f in res if f['moved']]
    pick={}
    for f in sorted(L_,key=lambda f:(f['distinct'],f['opt']!='-O2',f['function'])):pick.setdefault(f['distinct'],f['function'])
    with cf.ProcessPoolExecutor(5) as ex:
        if PART=='off':
            g=collections.defaultdict(list)
            for i,m,b,o in ex.map(offsets,mv):g[i.rsplit(':',1)[0],m,b,json.dumps(o)].append(i)
            for k,v in g.items():print(len(v),*k,flush=True)
        else:
            for i,f in [(i,ex.submit(variants,i)) for i in pick.values()]:
                try:print(i,f.result()[1:],flush=True)
                except Exception as e:print(i,'ERR',repr(e),flush=True)
