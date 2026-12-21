import warnings; warnings.filterwarnings('ignore')
# "Logic base" v1: bricks (operations), evolutionary formula search, a library that turns frequent pieces
# into new bricks ("new numbers"), a guide that learns which bricks succeed, and a judge on unseen data.
import numpy as np, random, math, collections, time
import sys
NAMES=['n']
def col(M,i): return M[:,i]
def safe(x): return np.nan_to_num(np.clip(x,-1e6,1e6),nan=0.0)
BIN={'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,
     '/':lambda a,b:np.where(np.abs(b)>1e-3,a/np.where(np.abs(b)>1e-3,b,1),0.0),
     'max':np.maximum,'min':np.minimum,'pow':lambda a,b:np.sign(a)*np.abs(a)**np.clip(np.round(b),0,3),
     'pw':lambda a,b:np.sign(a)*np.abs(a)**np.clip(b,-3,3),'idiv':lambda a,b:np.where(np.abs(b)>=1,np.floor(a/np.where(np.abs(b)>=1,b,1)),0.0),
     'mod':lambda a,b:np.where(np.abs(np.round(b))>=1,np.mod(np.round(a),np.where(np.abs(np.round(b))>=1,np.round(b),1)),0.0)}
UN={'neg':lambda a:-a,'sq':lambda a:a*a,'sqrt':lambda a:np.sqrt(np.abs(a)),'log2':lambda a:np.log2(1+np.abs(a)),
    'fact':lambda a:np.array([math.factorial(int(min(max(round(v),0),8))) for v in a],dtype=float),
    'exp':lambda a:np.exp(np.clip(a,-5,20)),'pow2':lambda a:2.0**np.clip(a,-10,40),'floor':np.floor,'ceil':np.ceil,'gt1':lambda a:(a>1).astype(float)}
import math as _m
CONSTS0=[round(x,8) for x in [_m.pi,_m.e,(1+5**.5)/2,2**.5,3**.5,_m.log(2),_m.log(10),0.5,1/3,0.25,0.2,0.1,
        0.0,1.0,2.0,3.0,4.0,5.0,6.0,7.0,8.0,9.0,10.0,12.0,1/6,2/3,1.5,100.0,1/_m.sqrt(5),_m.log((1+5**.5)/2)]]
from fractions import Fraction as _F
_ex=set(CONSTS0)
for p in range(0,60):
    for q in range(1,25):
        _ex.add(round(p/q,8))
_ex|={round(c*k,8) for c in [_m.pi,_m.e,(1+5**.5)/2,2**.5] for k in range(1,30)}
CONSTS=sorted(_ex)[:1000]
print('констант:',len(CONSTS))
LIB={}   # learned bricks: name -> tree
def ev(t,M):
    if isinstance(t,str):
        if t in LIB: return ev(LIB[t],M)
        return col(M,NAMES.index(t))
    if isinstance(t,float): return np.full(len(M),t)
    op=t[0]
    if op in BIN: return safe(BIN[op](ev(t[1],M),ev(t[2],M)))
    return safe(UN[op](ev(t[1],M)))
def size(t): return 1 if not isinstance(t,tuple) else 1+sum(size(c) for c in t[1:])
W=collections.Counter()      # guide parameters: success weight of each brick
def pick(keys): 
    w=np.array([1.0+W[k] for k in keys]); return keys[np.random.choice(len(keys),p=w/w.sum())]
def rand_tree(d):
    if d==0 or random.random()<0.3:
        r=random.random()
        if r<0.30: return random.choice(CONSTS)
        return pick(NAMES+list(LIB))
    if random.random()<0.6: return (pick(list(BIN)),rand_tree(d-1),rand_tree(d-1))
    return (pick(list(UN)),rand_tree(d-1))
def subtrees(t,path=()):
    yield path,t
    if isinstance(t,tuple):
        for i,c in enumerate(t[1:],1): yield from subtrees(c,path+(i,))
def replace(t,path,new):
    if not path: return new
    l=list(t); l[path[0]]=replace(t[path[0]],path[1:],new); return tuple(l)
def mutate(t):
    p,_=random.choice(list(subtrees(t))); return replace(t,p,rand_tree(2))
def cross(a,b):
    pa,_=random.choice(list(subtrees(a))); _,sb=random.choice(list(subtrees(b))); return replace(a,pa,sb)
def fit(t,M):
    y=M[:,-1]; pr=np.round(ev(t,M)); return np.mean(pr==y)
def score(t):
    pr=ev(t,TR); y=TR[:,-1]; rel=np.mean(np.abs(pr-y)/(np.abs(y)+1))
    return fit(t,TR)-0.3*min(rel,3)-0.01*size(t)
def show(t):
    if isinstance(t,str): return t
    if isinstance(t,float): return f'{t:g}'
    if t[0] in BIN: return f'({show(t[1])} {t[0]} {show(t[2])})' if t[0] in '+-*/' else f'{t[0]}({show(t[1])}, {show(t[2])})'
    return f'{t[0]}({show(t[1])})'
def bricks(t):
    if isinstance(t,tuple):
        yield t[0]
        for c in t[1:]: yield from bricks(c)
    elif isinstance(t,str): yield t
def leaves(t,path=()):
    if isinstance(t,float): yield path
    elif isinstance(t,tuple):
        for i,c in enumerate(t[1:],1): yield from leaves(c,path+(i,))
def getp(t,p):
    for i in p: t=t[i]
    return t
def tune(t,iters=60):
    best=t; bs=score(t)
    for _ in range(iters):
        ps=list(leaves(best))
        if not ps: break
        p=random.choice(ps); v=getp(best,p)
        cand=replace(best,p,round(v*(1+np.random.normal(0,0.1))+np.random.choice([0,0,0,1,-1]),8))
        sc=score(cand)
        if sc>bs: best,bs=cand,sc
    return best
def evolve(gens=120,pop=400):
    P=[rand_tree(3) for _ in range(pop)]
    for g in range(gens):
        S=sorted(P,key=score,reverse=True); elite=S[:30]
        P=elite+[ (cross(random.choice(elite),random.choice(S[:100])) if random.random()<0.5 else mutate(random.choice(S[:100]))) for _ in range(pop-30)]
        P=[t if size(t)<=25 else rand_tree(3) for t in P]
        if g%20==19: P[:10]=[tune(t) for t in sorted(P,key=score,reverse=True)[:10]]
    return sorted(P,key=score,reverse=True)

import math
from sympy import divisor_count, fibonacci, isprime
TASKS={
 'треугольные числа n(n+1)/2': lambda n: n*(n+1)//2,
 'факториал n!': lambda n: math.factorial(n),
 '2^n - 1': lambda n: 2**n-1,
 'число делителей n': lambda n: int(divisor_count(n)),
 'числа Фибоначчи': lambda n: int(fibonacci(n)),
 'сумма квадратов 1..n': lambda n: n*(n+1)*(2*n+1)//6,
}
for name,f in TASKS.items():
    ns=list(range(1,9)) if name in ('факториал n!',) else list(range(1,16))
    M=np.array([[n,f(n)] for n in ns],dtype=float)
    r=np.random.default_rng(3); idx=r.permutation(len(M)); c=int(.7*len(M))
    TR,TE=M[idx[:c]],M[idx[c:]]
    LIB.clear(); W.clear(); random.seed(1); np.random.seed(1)
    best=None
    for rnd in range(3):
        P=evolve(gens=80,pop=300); b=P[0]
        if best is None or score(b)>score(best): best=b
        top=P[:20]
        for t in top:
            for bb in bricks(t): W[bb]+=1
        cnt=collections.Counter(s for t in top for _,s in subtrees(t) if isinstance(s,tuple) and 3<=size(s)<=7)
        for s,cc in cnt.most_common(2):
            if cc>=3 and s not in LIB.values(): LIB[f'N{len(LIB)+1}']=s
    def expand(t):
        if isinstance(t,str) and t in LIB: return expand(LIB[t])
        if isinstance(t,tuple): return (t[0],)+tuple(expand(c) for c in t[1:])
        return t
    print(f'{name}: на невиданных n {fit(best,TE):.0%}, на учебных {fit(best,TR):.0%} | формула: {show(expand(best))}',flush=True)
