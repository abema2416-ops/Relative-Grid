# Evolution of SEARCH METHODS (author's plan): a genome is no longer only brick weights but the solver's own
# technique: population size, elite share, cross/mutate ratio, formula size limit, how often to tune constants,
# restarts, residual-correction rounds, start depth, chance of an 'if' crutch, generations per run, plus weights.
# Training uses a bank of ~40 different sequences; every generation each branch gets a NEW random sample,
# so a branch cannot memorise tasks. Final test: 12 tasks never used in training.
exec(open('logicbase6.py').read().rsplit("if __name__=='__main__':",1)[0])
import copy, time, signal, sys, math as _m
from multiprocessing import Pool
from sympy import divisor_count, fibonacci, totient, primepi, isprime
sys.setrecursionlimit(3000)
def lucas(n):
    a,b=2,1
    for _ in range(n): a,b=b,a+b
    return a
def pell(n):
    a,b=0,1
    for _ in range(n): a,b=b,2*b+a
    return a
def trib(n):
    a,b,c=0,0,1
    for _ in range(n): a,b,c=b,c,a+b+c
    return a
BANK=[lambda n:n*(n+1)//2, lambda n:n*n, lambda n:n**3, lambda n:2*n+1, lambda n:3*n-2, lambda n:n*(n-1),
 lambda n:(n*(n+1)//2)**2, lambda n:n*(n+1)*(n+2)//6, lambda n:2**n, lambda n:3**n, lambda n:2**n-1, lambda n:2**n+n,
 lambda n:int(fibonacci(n)), lambda n:int(fibonacci(n+1)), lambda n:trib(n), lambda n:pell(n),
 lambda n:int(divisor_count(n)), lambda n:int(totient(n)), lambda n:int(primepi(n)), lambda n:int(isprime(n)),
 lambda n:n%3, lambda n:n%2, lambda n:n//2, lambda n:n//3, lambda n:n*n%7,
 lambda n:n//2 if n%2==0 else 3*n+1, lambda n:n if n%2 else 0, lambda n:(-1)**n*n, lambda n:min(n,10), lambda n:abs(n-10),
 lambda n:_m.factorial(min(n,12))//_m.factorial(max(min(n,12)-2,0)), lambda n:n*n+n+41, lambda n:int(n**.5), lambda n:n.bit_length(),
 lambda n:bin(n).count('1'), lambda n:sum(int(c) for c in str(n)),
 # held-out test tasks (never used in training):
 lambda n:n*(n+1)*(2*n+1)//6, lucas, lambda n:sum(k for k in range(1,n+1) if n%k==0), lambda n:4**n-1, lambda n:n**4,
 lambda n:n*(3*n-1)//2, lambda n:int(fibonacci(n))*2, lambda n:n%4, lambda n:(n*n)//3, lambda n:2*n*n-n, lambda n:n**3-n, lambda n:3*2**n]
NTEST=12; TRAIN_IDX=list(range(len(BANK)-NTEST)); TEST_IDX=list(range(len(BANK)-NTEST,len(BANK)))
def make(f):
    rows=[[n,f(n-1) if n>1 else 0,f(n-2) if n>2 else 0,f(n)] for n in range(1,21)]
    M=np.array(rows,dtype=float); r=np.random.default_rng(3); idx=r.permutation(len(M)); c=int(.7*len(M))
    return Task(['n','p1','p2'],M),M[idx[:c]],M[idx[c:]]
DEF={'pop':300,'elite':30,'pc':0.5,'maxs':25,'tune':20,'rounds':3,'corr':3,'depth':3,'pif':0.06,'gens':80,'W':{}}
G=dict(DEF)
def rand_tree_g(T,d,insum=False):
    if d>0 and random.random()<G['pif']: return ('if',('gt1',_rt(T,d-1,insum)),_rt(T,d-1,insum),_rt(T,d-1,insum))
    t=_rt(T,d,insum)
    return t if not (isinstance(t,tuple) and t[0]=='if') else _rt(T,d,insum)
def evolve_g(T,M,y,gens):
    pop,el=G['pop'],G['elite']
    P=[rand_tree_g(T,G['depth']) for _ in range(pop)]; sc=lambda t:score(t,T,M,y)
    for g in range(gens):
        S=sorted(P,key=sc,reverse=True)
        if np.all(np.round(ev(S[0],T,M))==y): return S,g+1
        E=S[:el]; top=S[:max(el,pop//3)]
        P=E+[(cross(random.choice(E),random.choice(top)) if random.random()<G['pc'] else mutate(T,random.choice(top))) for _ in range(pop-el)]
        P=[t if size(t)<=G['maxs'] else rand_tree_g(T,G['depth']) for t in P]
        if G['tune'] and g%G['tune']==G['tune']-1: P[:10]=[tune(t,T,M,y) for t in sorted(P,key=sc,reverse=True)[:10]]
    return sorted(P,key=sc,reverse=True),gens
def solve_g(T,TR):
    y=TR[:,-1]; best=None
    for r in range(G['rounds']):
        P,g=evolve_g(T,TR,y,G['gens']); b=P[0]
        if best is None or score(b,T,TR,y)>score(best,T,TR,y): best=b
        if np.all(np.round(ev(best,T,TR))==y): break
    for c in range(G['corr']):
        res=y-ev(best,T,TR)
        if np.all(np.abs(res)<0.5): break
        fix,g=evolve_g(T,TR,res,max(10,G['gens']*3//4)); cand=('+',best,fix[0])
        if score(cand,T,TR,y)>score(best,T,TR,y): best=cand
    return best
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
PER=3   # seconds per task
def run(args):
    g,idxs,seed=args
    G.clear(); G.update(g); W.clear(); W.update(g['W']); LIB.clear()
    random.seed(seed); np.random.seed(seed); tot=0.0; acc=0.0
    for i in idxs:
        T,TR,TE=make(BANK[i]); t1=time.time(); best=[None]
        try:
            signal.setitimer(signal.ITIMER_REAL,PER); best[0]=solve_g(T,TR); signal.setitimer(signal.ITIMER_REAL,0)
        except Exception: pass
        signal.setitimer(signal.ITIMER_REAL,0); tot+=time.time()-t1
        try:
            if best[0] is not None: acc+=fit(best[0],T,TE,TE[:,-1])
        except Exception: pass
    return tot,acc/len(idxs)
RANGES={'pop':(40,600,int),'elite':(4,80,int),'pc':(0.05,0.95,float),'maxs':(9,41,int),'tune':(0,40,int),
        'rounds':(1,5,int),'corr':(0,5,int),'depth':(2,5,int),'pif':(0.0,0.3,float),'gens':(10,150,int)}
def g_mut(g):
    n=copy.deepcopy(g)
    for k in random.sample(list(RANGES),3):
        lo,hi,tp=RANGES[k]; v=n[k]*float(np.exp(np.random.normal(0,0.35))) if n[k] else (lo+hi)/4
        n[k]=tp(min(hi,max(lo,v)))
    n['elite']=min(n['elite'],n['pop']//2)
    for k in random.sample(list(UN)+list(BIN)+['sum','if'],2): n['W'][k]=n['W'].get(k,0)+random.choice([1,2,4])
    return n
def g_cross(a,b):
    n={k:(a[k] if random.random()<.5 else b[k]) for k in RANGES}
    n['W']={k:(a['W'].get(k,0)+b['W'].get(k,0))/2 for k in set(a['W'])|set(b['W'])}
    n['elite']=min(n['elite'],n['pop']//2); return n
vf=lambda tot,acc,k:acc-tot/(100*PER*k)
def brief(g): return f"пап {g['pop']}, элита {g['elite']}, скрещ {g['pc']:.2f}, размер≤{g['maxs']}, поколений {g['gens']}, подстройка /{g['tune']}, рестартов {g['rounds']}, поправок {g['corr']}, глубина {g['depth']}, «если» {g['pif']:.2f}"
if __name__=='__main__':
    random.seed(5); np.random.seed(5)
    NS,NB,K=4,3,8
    species=[[copy.deepcopy(DEF)]+[g_mut(DEF) for _ in range(NB-1)] if s==0 else [g_mut(g_mut(DEF)) for _ in range(NB)] for s in range(NS)]
    P=Pool(2); t0=time.time(); GEN=10
    for gen in range(GEN):
        sample=random.sample(TRAIN_IDX,K)        # new tasks every generation
        jobs=[(g,sample,gen) for sp in species for g in sp]; res=P.map(run,jobs); i=0; line=[]
        for s,sp in enumerate(species):
            sc=[]
            for g in sp: tot,acc=res[i]; i+=1; sc.append((vf(tot,acc,K),tot,acc,g))
            sc.sort(key=lambda z:-z[0]); b=sc[0][3]; species[s]=[b,g_mut(b),g_mut(b)]
            line.append(f'вид{s+1}: {sc[0][2]:.0%}/{sc[0][1]:.0f}с')
        print(f'поколение {gen+1}: '+'  '.join(line)+f'   ({time.time()-t0:.0f} с)',flush=True)
        if gen%3==2:
            rs=random.sample(TRAIN_IDX,10); r=P.map(run,[(sp[0],rs,500+gen) for sp in species])
            race=sorted(((vf(*r[s],10),s) for s in range(NS)),reverse=True); w1,w2,lo=race[0][1],race[1][1],race[-1][1]
            species[lo]=[g_cross(species[w1][0],species[w2][0]),g_mut(species[w1][0]),g_cross(species[w2][0],species[w1][0])]
            print(f'  ГОНКА на 10 других задачах: 1-й вид {w1+1}, 2-й вид {w2+1}; вид {lo+1} вымер → помесь',flush=True)
    leaders=[sp[0] for sp in species]
    hyb=g_cross(g_cross(leaders[0],leaders[1]),g_cross(leaders[2],leaders[3]))
    cands=[('с нуля (старые приёмы)',copy.deepcopy(DEF)),('гибрид видов',hyb)]+[(f'вид {s+1}',g) for s,g in enumerate(leaders)]
    print(f'\nФИНАЛ на {NTEST} НОВЫХ задачах, по {PER} с на задачу, 3 прогона, среднее:',flush=True)
    r=P.map(run,[(g,TEST_IDX,sd) for _,g in cands for sd in (11,12,13)])
    for k,(name,g) in enumerate(cands):
        t=sum(r[3*k+j][0] for j in range(3))/3; a=sum(r[3*k+j][1] for j in range(3))/3; accs=[r[3*k+j][1] for j in range(3)]
        print(f'  {name}: точность {a:.0%} (прогоны {", ".join(f"{x:.0%}" for x in accs)}), время {t:.0f} с',flush=True)
    for k,(name,g) in enumerate(cands[:3]): print(f'  приёмы «{name}»: {brief(g)}')
