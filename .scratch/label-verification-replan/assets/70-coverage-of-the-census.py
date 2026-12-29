import json,random,collections,time,statistics as st,sys
sys.path.insert(0,'.')
import capstone as cs
from oracle.harness.func import census as S, corpus as C
random.seed(1)
def walk(code,stop):
    I={i.address:i for i in S.MD.disasm(code,0)}; seen=set(); st_=[0]; cond=set()
    while st_:
        pc=st_.pop()
        if pc in seen or pc not in I: continue
        seen.add(pc); i=I[pc]
        if i.mnemonic=='ret': continue
        if i.mnemonic=='call' and stop: continue
        if i.group(cs.CS_GRP_JUMP):
            st_.append(i.operands[0].imm)
            if i.mnemonic=='jmp': continue
            cond.add((pc,i.mnemonic in S.RELATIONAL))
        st_.append(pc+i.size)
    return seen,cond
mix=[json.loads(l) for l in open('oracle/build/v59/detect/final_mix.jsonl')]
s=random.sample(mix,2000); fr=[];rel=[0,0,0]; none=0
for r,c in zip(s,C.assemble([r['sequence'] for r in s])):
    if c is None: continue
    a,ca=walk(c[0],True); b,cb=walk(c[0],False)
    fr.append(len(a)/len(b)); rel[0]+=len(cb); rel[1]+=len(ca); rel[2]+=sum(x[1] for x in ca)
print('functions',len(fr),'share of reachable instructions seen before a call: mean',round(st.mean(fr),3),'median',round(st.median(fr),3),'fully seen',round(sum(f==1 for f in fr)/len(fr),3))
print('conditional jumps reachable',rel[0],'walked',rel[1],'walked and relational',rel[2])
from v59 import build as B
from oracle.harness.func import lift as L
fs=list(B.real_functions('train').values()); t=time.time(); n=0
for f in fs:
    w=L.World(C.assemble([f['text']])[0][0])
    for k in range(100):
        w.run({r:L.OBJ+L.OBJ_STEP*(j+1) for j,r in enumerate(S.ARGS)},{},lambda pc,a,z:0); n+=1
print('emulated runs per second, one core',round(n/(time.time()-t)))
