# Logic base v4: ~100 constants, case-split crutches ('if'), persistent experience (library + guide weights
# carried from task to task), early stop when exact, generations counted.
exec(open('logicbase5.py').read().split("if __name__=='__main__':")[0])
import pickle, time
extra=[13,14,15,16,17,18,19,25,30,50,1000,1/7,1/8,1/9,0.3,0.4,0.6,0.7,0.8,0.9,3/4,4/3,5/2,7/2,0.01,0.001,
       math.e**2,math.pi**2,math.log(3),5**.5,7**.5,0.5772156649,0.9159655942,1.2020569032,math.sqrt(math.pi),
       1/math.pi,1/math.e,2*math.e,math.pi/4,math.pi/3,math.pi/6,1.1,1.2,1.25,1.75,2.5,3.5,4.5,0.05,64,
       128,256,32,9/4,1/16,1/24,1/120,-1,-2,-0.5]
CONSTS[:]=sorted(set(CONSTS+[round(float(x),8) for x in extra]))
BIN['if']=None
def ev(t,T,M,k=None):
    if isinstance(t,str):
        if t in LIB: return ev(LIB[t],T,M,k)
        if t=='k': return k if k is not None else M[:,0]
        return M[:,T.names.index(t)]
    if isinstance(t,(float,int)): return np.full(len(M),float(t))
    op=t[0]
    if op=='sum':
        n=np.round(M[:,0]); acc=np.zeros(len(M))
        for kk in range(1,int(n.max())+1): acc+=np.where(kk<=n,ev(t[1],T,M,np.full(len(M),float(kk))),0.0)
        return safe(acc)
    if op=='if': return np.where(ev(t[1],T,M,k)>0.5,ev(t[2],T,M,k),ev(t[3],T,M,k))
    if op in BIN: return safe(BIN[op](ev(t[1],T,M,k),ev(t[2],T,M,k)))
    return safe(UN[op](ev(t[1],T,M,k)))
_rt=rand_tree
def rand_tree(T,d,insum=False):
    if d>0 and random.random()<0.06: return ('if',('gt1',_rt(T,d-1,insum)),_rt(T,d-1,insum),_rt(T,d-1,insum))
    t=_rt(T,d,insum)
    return t if not (isinstance(t,tuple) and t[0]=='if') else _rt(T,d,insum)
BIN.pop('if')
_show=show
def show(t):
    if isinstance(t,tuple) and t[0]=='if': return f'[если {show(t[1])} то {show(t[2])} иначе {show(t[3])}]'
    return _show(t) if not isinstance(t,tuple) else (f'Σ_k({show(t[1])})' if t[0]=='sum' else (f'({show(t[1])} {t[0]} {show(t[2])})' if t[0] in '+-*/' else (f'{t[0]}({show(t[1])}, {show(t[2])})' if t[0] in BIN else f'{t[0]}({show(t[1])})')))
def evolve(T,M,y,gens=80,pop=300):
    P=[rand_tree(T,3) for _ in range(pop)]; sc=lambda t:score(t,T,M,y)
    for g in range(gens):
        S=sorted(P,key=sc,reverse=True)
        if np.all(np.round(ev(S[0],T,M))==y): return S,g+1
        el=S[:30]
        P=el+[(cross(random.choice(el),random.choice(S[:100])) if random.random()<0.5 else mutate(T,random.choice(S[:100]))) for _ in range(pop-30)]
        P=[t if size(t)<=25 else rand_tree(T,3) for t in P]
        if g%20==19: P[:10]=[tune(t,T,M,y) for t in sorted(P,key=sc,reverse=True)[:10]]
    return sorted(P,key=sc,reverse=True),gens
def solve(T,TR,keep):
    if not keep: LIB.clear(); W.clear()
    y=TR[:,-1]; best=None; gens_total=0
    for r in range(3):
        P,g=evolve(T,TR,y); gens_total+=g; b=P[0]
        if best is None or score(b,T,TR,y)>score(best,T,TR,y): best=b
        for t in P[:20]:
            for _,s in subtrees(t):
                if isinstance(s,tuple): W[s[0]]+=1
        cnt=collections.Counter(s for t in P[:20] for _,s in subtrees(t) if isinstance(s,tuple) and 3<=size(s)<=7)
        for s,c in cnt.most_common(2):
            if c>=3 and s not in LIB.values() and not any(isinstance(x,str) and x in T.names and x not in ('n','k') for _,x in subtrees(s)): LIB[f'N{len(LIB)+1}']=s
        if np.all(np.round(ev(best,T,TR))==y): break
    for c in range(3):
        res=y-ev(best,T,TR)
        if np.all(np.abs(res)<0.5): break
        fix,g=evolve(T,TR,res,gens=60); gens_total+=g; cand=('+',best,fix[0])
        if score(cand,T,TR,y)>score(best,T,TR,y): best=cand
    return expand(best),gens_total
if __name__=='__main__':
    from sympy import divisor_count, fibonacci, catalan
    print('констант:',len(CONSTS))
    TASKS=[('треугольные',lambda n:n*(n+1)//2),('сумма квадратов',lambda n:n*(n+1)*(2*n+1)//6),('сумма кубов',lambda n:(n*(n+1)//2)**2),
           ('число делителей',lambda n:int(divisor_count(n))),('сумма делителей',lambda n:sum(k for k in range(1,n+1) if n%k==0)),
           ('Фибоначчи',lambda n:int(fibonacci(n))),('Люка (2,1,3,4,7…)',lambda n:[2,1][n] if n<2 else None),
           ('3^n',lambda n:3**n),('n чётное? n/2 : 3n+1',lambda n:n//2 if n%2==0 else 3*n+1)]
    def lucas(n):
        a,b=2,1
        for _ in range(n): a,b=b,a+b
        return a
    TASKS[6]=('числа Люка',lucas)
    for keep in (False,True):
        random.seed(7); np.random.seed(7); LIB.clear(); W.clear()
        print(f"\n=== {'С ОПЫТОМ (кенты переносятся)' if keep else 'БЕЗ опыта (каждая задача с нуля)'} ===",flush=True)
        tot=0
        for name,f in TASKS:
            ns=list(range(1,21)); rows=[[n,f(n-1) if n>1 else 0,f(n-2) if n>2 else 0,f(n)] for n in ns]
            M=np.array(rows,dtype=float); r=np.random.default_rng(3); idx=r.permutation(len(M)); c=int(.7*len(M))
            T=Task(['n','p1','p2'],M); TR,TE=M[idx[:c]],M[idx[c:]]
            t0=time.time(); b,g=solve(T,TR,keep); tot+=g
            print(f'{name}: невиданные {fit(b,T,TE,TE[:,-1]):.0%}, поколений {g}, {time.time()-t0:.0f} с | {show(b)}',flush=True)
        print(f'всего поколений: {tot}; кентов в памяти: {len(LIB)}')
