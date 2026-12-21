# Logic base v3: ~40 constants, series brick SUM_{k=1..n}, previous-value bricks p1=a(n-1), p2=a(n-2),
# divisibility brick, residual correction (find where the formula is wrong, build a formula for the error,
# add it), simplicity pressure, constant tuning, library of new numbers, guide weights.
import numpy as np, random, math, collections, warnings
warnings.filterwarnings('ignore')
CONSTS=[round(x,8) for x in [math.pi,math.e,(1+5**.5)/2,2**.5,3**.5,math.log(2),math.log(10),0.5,1/3,0.25,0.2,0.1,
        0,1,2,3,4,5,6,7,8,9,10,12,1/6,2/3,1.5,100,1/math.sqrt(5),math.log((1+5**.5)/2),
        11,16,20,24,0.75,0.125,1/12,5/6,math.pi/2,2*math.pi]]
def safe(x): return np.nan_to_num(np.clip(x,-1e9,1e9),nan=0.0,posinf=1e9,neginf=-1e9)
BIN={'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,
     '/':lambda a,b:np.where(np.abs(b)>1e-3,a/np.where(np.abs(b)>1e-3,b,1),0.0),
     'max':np.maximum,'min':np.minimum,'pw':lambda a,b:np.sign(a)*np.abs(a)**np.clip(b,-3,3),
     'idiv':lambda a,b:np.where(np.abs(b)>=1,np.floor(a/np.where(np.abs(b)>=1,b,1)),0.0),
     'mod':lambda a,b:np.where(np.abs(np.round(b))>=1,np.mod(np.round(a),np.where(np.abs(np.round(b))>=1,np.round(b),1)),0.0),
     'divides':lambda a,b:((np.abs(np.round(a))>=1)&(np.mod(np.round(b),np.where(np.abs(np.round(a))>=1,np.round(a),1))==0)).astype(float)}
UN={'neg':lambda a:-a,'sq':lambda a:a*a,'sqrt':lambda a:np.sqrt(np.abs(a)),'log2':lambda a:np.log2(1+np.abs(a)),
    'fact':lambda a:np.array([math.factorial(int(min(max(round(v),0),12))) for v in a],dtype=float),
    'exp':lambda a:np.exp(np.clip(a,-5,20)),'pow2':lambda a:2.0**np.clip(a,-10,40),'floor':np.floor,'gt1':lambda a:(a>1).astype(float)}
class Task:
    def __init__(s,names,M,seq=False): s.names=names; s.M=M; s.seq=seq
def ev(t,T,M,k=None):
    if isinstance(t,str):
        if t in LIB: return ev(LIB[t],T,M,k)
        if t=='k': return k if k is not None else M[:,0]
        return M[:,T.names.index(t)]
    if isinstance(t,(float,int)): return np.full(len(M),float(t))
    op=t[0]
    if op=='sum':
        n=np.round(M[:,0]); acc=np.zeros(len(M))
        for kk in range(1,int(n.max())+1):
            acc+=np.where(kk<=n, ev(t[1],T,M,np.full(len(M),float(kk))),0.0)
        return safe(acc)
    if op in BIN: return safe(BIN[op](ev(t[1],T,M,k),ev(t[2],T,M,k)))
    return safe(UN[op](ev(t[1],T,M,k)))
def size(t): return 1 if not isinstance(t,tuple) else 1+sum(size(c) for c in t[1:])
LIB={}; W=collections.Counter()
def pick(keys):
    w=np.array([1.0+W[k] for k in keys]); return keys[np.random.choice(len(keys),p=w/w.sum())]
def rand_tree(T,d,insum=False):
    if d==0 or random.random()<0.3:
        if random.random()<0.25: return random.choice(CONSTS)
        pool=T.names+list(LIB)+(['k'] if insum else [])
        return pick(pool)
    r=random.random()
    if r<0.08 and not insum: return ('sum',rand_tree(T,d-1,True))
    if r<0.65: return (pick(list(BIN)),rand_tree(T,d-1,insum),rand_tree(T,d-1,insum))
    return (pick(list(UN)),rand_tree(T,d-1,insum))
def subtrees(t,path=()):
    yield path,t
    if isinstance(t,tuple):
        for i,c in enumerate(t[1:],1): yield from subtrees(c,path+(i,))
def replace(t,path,new):
    if not path: return new
    l=list(t); l[path[0]]=replace(t[path[0]],path[1:],new); return tuple(l)
def has_sum_above(t,path):
    cur=t
    for i in path:
        if isinstance(cur,tuple) and cur[0]=='sum': return True
        cur=cur[i]
    return False
def mutate(T,t):
    p,_=random.choice(list(subtrees(t))); return replace(t,p,rand_tree(T,2,has_sum_above(t,p)))
def cross(a,b):
    pa,_=random.choice(list(subtrees(a))); _,sb=random.choice(list(subtrees(b))); return replace(a,pa,sb)
def fit(t,T,M,y): return np.mean(np.round(ev(t,T,M))==y)
def score(t,T,M,y):
    pr=ev(t,T,M); rel=np.mean(np.abs(pr-y)/(np.abs(y)+1))
    return np.mean(np.round(pr)==y)-0.3*min(rel,3)-0.01*size(t)
def leaves(t,path=()):
    if isinstance(t,(float,int)): yield path
    elif isinstance(t,tuple):
        for i,c in enumerate(t[1:],1): yield from leaves(c,path+(i,))
def getp(t,p):
    for i in p: t=t[i]
    return t
def tune(t,T,M,y,iters=60):
    best=t; bs=score(t,T,M,y)
    for _ in range(iters):
        ps=list(leaves(best))
        if not ps: break
        p=random.choice(ps); v=getp(best,p)
        c=replace(best,p,round(float(v)*(1+np.random.normal(0,0.1))+np.random.choice([0,0,0,1,-1]),8))
        sc=score(c,T,M,y)
        if sc>bs: best,bs=c,sc
    return best
def evolve(T,M,y,gens=80,pop=300):
    P=[rand_tree(T,3) for _ in range(pop)]
    for g in range(gens):
        S=sorted(P,key=lambda t:score(t,T,M,y),reverse=True); el=S[:30]
        P=el+[(cross(random.choice(el),random.choice(S[:100])) if random.random()<0.5 else mutate(T,random.choice(S[:100]))) for _ in range(pop-30)]
        P=[t if size(t)<=25 else rand_tree(T,3) for t in P]
        if g%20==19: P[:10]=[tune(t,T,M,y) for t in sorted(P,key=lambda t:score(t,T,M,y),reverse=True)[:10]]
    return sorted(P,key=lambda t:score(t,T,M,y),reverse=True)
def solve(T,TR,TE,rounds=3,corr=3):
    LIB.clear(); W.clear(); random.seed(1); np.random.seed(1)
    y=TR[:,-1]; best=None
    for r in range(rounds):
        P=evolve(T,TR,y); b=P[0]
        if best is None or score(b,T,TR,y)>score(best,T,TR,y): best=b
        top=P[:20]
        for t in top:
            for _,s in subtrees(t):
                if isinstance(s,tuple): W[s[0]]+=1
                elif isinstance(s,str): W[s]+=1
        cnt=collections.Counter(s for t in top for _,s in subtrees(t) if isinstance(s,tuple) and 3<=size(s)<=7)
        for s,c in cnt.most_common(2):
            if c>=3 and s not in LIB.values(): LIB[f'N{len(LIB)+1}']=s
    # residual correction: find where it is wrong, build a formula for the error, add it
    for c in range(corr):
        res=y-ev(best,T,TR)
        if np.all(np.abs(res)<0.5): break
        P=evolve(T,TR,res,gens=60); fix=P[0]
        cand=('+',best,fix)
        if score(cand,T,TR,y)>score(best,T,TR,y): best=cand
    return best
def expand(t):
    if isinstance(t,str) and t in LIB: return expand(LIB[t])
    if isinstance(t,tuple): return (t[0],)+tuple(expand(c) for c in t[1:])
    return t
def show(t):
    if isinstance(t,str): return t
    if isinstance(t,(float,int)): return f'{float(t):g}'
    if t[0]=='sum': return f'Σ_k({show(t[1])})'
    if t[0] in '+-*/': return f'({show(t[1])} {t[0]} {show(t[2])})'
    if t[0] in BIN: return f'{t[0]}({show(t[1])}, {show(t[2])})'
    return f'{t[0]}({show(t[1])})'
if __name__=='__main__':
    from sympy import divisor_count, fibonacci
    TASKS={'треугольные n(n+1)/2':lambda n:n*(n+1)//2,'факториал':lambda n:math.factorial(n),'2^n - 1':lambda n:2**n-1,
           'число делителей':lambda n:int(divisor_count(n)),'Фибоначчи':lambda n:int(fibonacci(n)),'сумма квадратов':lambda n:n*(n+1)*(2*n+1)//6}
    for name,f in TASKS.items():
        ns=list(range(1,13)) if name=='факториал' else list(range(1,21))
        rows=[]
        for n in ns:
            p1=f(n-1) if n-1>=1 else 0; p2=f(n-2) if n-2>=1 else 0
            rows.append([n,p1,p2,f(n)])
        M=np.array(rows,dtype=float); r=np.random.default_rng(3); idx=r.permutation(len(M)); c=int(.7*len(M))
        T=Task(['n','p1','p2'],M); TR,TE=M[idx[:c]],M[idx[c:]]
        b=solve(T,TR,TE)
        print(f'{name}: на невиданных n {fit(b,T,TE,TE[:,-1]):.0%} | формула: {show(expand(b))}',flush=True)
