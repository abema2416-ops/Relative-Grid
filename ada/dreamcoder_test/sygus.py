# АДВ на задачах редактирования текста SyGuS 2017 (те же, что у DreamCoder). Пользуется ТОЛЬКО грамматикой задачи.
# Перебор программ снизу вверх по размеру; программы с одинаковым поведением на примерах отбрасываются.
import sys, re, time, os, glob, json
def sexp(s):
    toks=re.findall(r'"(?:[^"]|"")*"|\(|\)|[^\s()]+',s); i=0
    def rd():
        nonlocal i; t=toks[i]; i+=1
        if t=='(':
            L=[]
            while toks[i]!=')': L.append(rd())
            i+=1; return L
        return t
    out=[]
    while i<len(toks): out.append(rd())
    return out
def lit(t):
    if isinstance(t,str) and t.startswith('"'): return ('S',t[1:-1].replace('""','"'))
    if isinstance(t,str) and re.fullmatch(r'-?\d+',t): return ('I',int(t))
    if t in('true','false'): return ('B',t=='true')
    return None
def SUB(s,i,n): return '' if (i<0 or i>=len(s) or n<=0) else s[i:i+n]
def IDX(s,t,i):
    if i<0 or i>len(s): return -1
    r=s.find(t,i); return r
def TOI(s): return int(s) if s.isdigit() else -1
OPS={'str.++':lambda a,b:a+b,'str.replace':lambda s,t,u:s.replace(t,u,1) if t else u+s,'str.at':lambda s,i:s[i] if 0<=i<len(s) else '',
 'int.to.str':lambda n:str(n) if n>=0 else '','str.substr':SUB,'str.len':len,'str.to.int':TOI,'str.indexof':IDX,'+':lambda a,b:a+b,'-':lambda a,b:a-b,
 'str.prefixof':lambda a,b:b.startswith(a),'str.suffixof':lambda a,b:b.endswith(a),'str.contains':lambda a,b:b in a,'ite':lambda c,x,y:x if c else y,
 'and':lambda a,b:a and b,'or':lambda a,b:a or b,'not':lambda a:not a,'=':lambda a,b:a==b,'<=':lambda a,b:a<=b,'>=':lambda a,b:a>=b}
def load(path):
    S=sexp(open(path).read()); fun=[x for x in S if isinstance(x,list) and x and x[0]=='synth-fun'][0]
    name,args,ret,gram=fun[1],fun[2],fun[3],fun[4]
    nts={g[0]:(g[1],g[2]) for g in gram}; argn=[a[0] for a in args]
    cons=[]
    for x in S:
        if isinstance(x,list) and x and x[0]=='constraint':
            e=x[1]; call,out=(e[1],e[2]) if isinstance(e[1],list) and e[1][0]==name else (e[2],e[1])
            ins=[lit(a)[1] for a in call[1:]]; cons.append((ins,lit(out)[1]))
    uniq=[];seen=set()
    for c in cons:
        k=json.dumps(c)
        if k not in seen: seen.add(k); uniq.append(c)
    return argn,nts,uniq,ret
def solve(path,budget=20.0,maxsize=12,want_bank=False,enum_budget=None):
    argn,nts,ex,ret=load(path); t0=time.time(); n=len(ex)
    target=tuple(o for _,o in ex)
    start=[k for k in nts][0]
    bank={k:{} for k in nts}   # nt → {value vector: (size, expr)}
    bysize={k:{} for k in nts}
    def put(nt,vec,size,expr):
        if vec in bank[nt]: return False
        bank[nt][vec]=(size,expr); bysize[nt].setdefault(size,[]).append(vec); return True
    # листья
    for nt,(ty,prods) in nts.items():
        for p in prods:
            if isinstance(p,str):
                if p in argn: put(nt,tuple(e[0][argn.index(p)] for e in ex),1,p)
                elif lit(p): put(nt,tuple([lit(p)[1]]*n),1,p)
    # нетерминал как продукция другого (Start → ntString)
    def alias():
        ch=True
        while ch:
            ch=False
            for nt,(ty,prods) in nts.items():
                for p in prods:
                    if isinstance(p,str) and p in nts:
                        for vec,(sz,e) in list(bank[p].items()):
                            if put(nt,vec,sz,e): ch=True
    alias()
    if target in bank[start]: return bank[start][target][1]
    import itertools
    for size in range(2,maxsize+1):
        for nt,(ty,prods) in nts.items():
            for p in prods:
                if not isinstance(p,list): continue
                op,kids=p[0],p[1:]
                if op not in OPS or not all(k in nts for k in kids): continue
                f=OPS[op]; ar=len(kids)
                # разбить size-1 на ar частей
                for parts in itertools.product(range(1,size),repeat=ar):
                    if sum(parts)!=size-1: continue
                    lists=[bysize[kids[j]].get(parts[j],[]) for j in range(ar)]
                    if any(not L for L in lists): continue
                    for combo in itertools.product(*lists):
                        if time.time()-t0>(enum_budget or budget): return (None,bank,nts,start,target) if want_bank else None
                        try: vec=tuple(f(*[c[i] for c in combo]) for i in range(n))
                        except Exception: continue
                        if any(isinstance(v,str) and len(v)>60 for v in vec): continue
                        e='('+op+' '+' '.join(bank[kids[j]][combo[j]][1] for j in range(ar))+')'
                        if put(nt,vec,size,e):
                            if nt==start and vec==target: return e
        alias()
        if target in bank[start]: return bank[start][target][1]
    return (None,bank,nts,start,target) if want_bank else None
# 2) «кент»: ответ = склейка кусков; каждый кусок — выражение из банка, одно и то же для всех примеров
def _concat(cand,target,idx,t0,budget,maxp=7):
    from collections import deque
    n=len(idx); Q=deque([((0,)*n,[])]); seen={(0,)*n}
    while Q:
        if time.time()-t0>budget: return None
        pos,P0=Q.popleft()
        if len(P0)>=maxp: continue
        for vec,(sz,e) in cand:
            np_=[]
            for j,i in enumerate(idx):
                v=vec[i]
                if not v or not target[i].startswith(v,pos[j]): np_=None;break
                np_.append(pos[j]+len(v))
            if np_ is None: continue
            np_=tuple(np_)
            if np_ in seen: continue
            seen.add(np_); P=P0+[e]
            if all(np_[j]==len(target[i]) for j,i in enumerate(idx)):
                expr=P[-1]
                for x in reversed(P[:-1]): expr=f'(str.++ {x} {expr})'
                return expr
            Q.append((np_,P))
    return None
def concat_solve(path,budget=20.0):
    t0=time.time()
    r=solve(path,budget,want_bank=True,enum_budget=budget*0.4)
    if isinstance(r,str): return r
    if r is None: return None
    _,bank,nts,start,target=r
    n=len(target)
    strnt=[k for k,(ty,_) in nts.items() if ty=='String']
    cands={}
    for k in strnt:
        for vec,(sz,e) in bank[k].items():
            if all(isinstance(v,str) for v in vec) and vec not in cands: cands[vec]=(sz,e)
    # цепочка замен с постоянными из грамматики: E → replace(E, c1, c2) до 4 раз
    lits=sorted({e for vec,(sz,e) in cands.items() if e.startswith('"')})
    vals={e:json.loads(e) for e in lits}
    small=sorted(cands.items(),key=lambda kv:kv[1][0])[:400]
    frontier=[(vec,e) for vec,(sz,e) in small]
    for depth in range(4):
        nxt=[]
        for vec,e in frontier:
            for a in lits:
                if not vals[a]: continue
                for b in lits:
                    if a==b: continue
                    if time.time()-t0>budget*0.6: break
                    w=tuple(v.replace(vals[a],vals[b],1) for v in vec)
                    if w==vec or w in cands: continue
                    ex=f'(str.replace {e} {a} {b})'; cands[w]=(99,ex)
                    if w==target: return ex
                    nxt.append((w,ex))
        frontier=nxt[:3000]
    cand=sorted(cands.items(),key=lambda kv:kv[1][0])
    allidx=list(range(n))
    # быстрый кент «прямое условие» до обычной склейки: ite(contains(переменная, постоянная), A, B)
    if any(isinstance(p,list) and p[0]=='ite' for (ty,prods) in nts.values() for p in prods) and any(isinstance(p,list) and p[0]=='str.contains' for (ty,prods) in nts.values() for p in prods):
        tq=time.time()
        varvecs=[(vec,e) for vec,(sz,e) in cands.items() if not e.startswith('"') and not e.startswith('(')]
        for vec,e in varvecs:
            for a in lits:
                s_=vals[a]
                if not s_ or time.time()-t0>budget*0.35: continue
                bv=tuple(s_ in v for v in vec)
                if not 0<sum(bv)<n: continue
                I=[i for i in range(n) if bv[i]]; J=[i for i in range(n) if not bv[i]]
                A=_concat(cand,target,I,t0,min(budget*0.35,(time.time()-t0)+1.0))
                if not A: continue
                B=_concat(cand,target,J,t0,min(budget*0.35,(time.time()-t0)+2.0))
                if B: return f'(ite (str.contains {e} {a}) {A} {B})'
    r1=_concat(cand,target,allidx,t0,budget*0.8)
    if r1: return r1
    # склейка с условием: ite(b, A, B), если в грамматике есть ite
    has_ite=any(isinstance(p,list) and p[0]=='ite' for (ty,prods) in nts.values() for p in prods)
    if not has_ite: return None
    boolnt=[k for k,(ty,_) in nts.items() if ty=='Bool']
    bools=[]
    for k in boolnt:
        for vec,(sz,e) in bank[k].items():
            if 0<sum(vec)<n: bools.append((sz,vec,e))
    # кент «прямое условие»: contains/prefixof/suffixof(переменная, постоянная) — строится сразу, без перебора
    if any(isinstance(p,list) and p[0] in ('str.contains','str.prefixof','str.suffixof') for (ty,prods) in nts.values() for p in prods):
        varvecs=[(vec,e) for vec,(sz,e) in cands.items() if not e.startswith('"') and not e.startswith('(')]
        for vec,e in varvecs:
            for a in lits:
                s_=vals[a]
                if not s_: continue
                for op,fn in (('str.contains',lambda x,y:y in x),('str.prefixof',lambda x,y:x.startswith(y)),('str.suffixof',lambda x,y:x.endswith(y))):
                    bv=tuple(fn(v,s_) for v in vec)
                    if 0<sum(bv)<n:
                        ex=f'({op} {e} {a})' if op=='str.contains' else f'({op} {a} {e})'
                        bools.append((1,bv,ex))
    bools.sort()
    for sz,vec,e in bools[:300]:
        if time.time()-t0>budget: return None
        I=[i for i in range(n) if vec[i]]; J=[i for i in range(n) if not vec[i]]
        t1=time.time(); lim=min(budget, (t1-t0)+max(0.3,(budget-(t1-t0))/8))
        A=_concat(cand,target,I,t0,lim)
        if not A: continue
        B=_concat(cand,target,J,t0,min(budget,(time.time()-t0)+max(0.3,(budget-(time.time()-t0))/4)))
        if B: return f'(ite {e} {A} {B})'
    return None
if __name__=='__main__':
    files=sorted(glob.glob(sys.argv[1]+'/*.sl')); budget=float(sys.argv[2]) if len(sys.argv)>2 else 20
    ok=0;tot=0;miss=[];t0=time.time();res={}
    for f in files:
        nm=os.path.basename(f)[:-3]
        if nm=='max3': continue
        tot+=1; r=concat_solve(f,budget); res[nm]=r
        if r: ok+=1
        else: miss.append(nm)
    print(f'решено: {ok}/{tot} = {100*ok/tot:.1f}%  за {time.time()-t0:.0f} с; бюджет {budget:.0f} с на задачу')
    print('не решено:',' '.join(miss))
    json.dump(res,open('sygus_result.json','w'),ensure_ascii=False,indent=0)
