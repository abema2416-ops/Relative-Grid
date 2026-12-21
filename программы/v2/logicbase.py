# "Logic base" v1: bricks (operations), evolutionary formula search, a library that turns frequent pieces
# into new bricks ("new numbers"), a guide that learns which bricks succeed, and a judge on unseen data.
import numpy as np, random, math, collections, time
A=np.load('eql_data.npy'); rng=np.random.default_rng(42); idx=rng.permutation(len(A)); cut=int(.8*len(A))
TR,TE=A[idx[:cut]],A[idx[cut:]]
NAMES=['w','D','R','E','maxh','turns','divp','ones','tall']
def col(M,i): return M[:,i]
def safe(x): return np.nan_to_num(np.clip(x,-1e6,1e6),nan=0.0)
BIN={'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,
     '/':lambda a,b:np.where(np.abs(b)>1e-3,a/np.where(np.abs(b)>1e-3,b,1),0.0),
     'max':np.maximum,'min':np.minimum,'pow':lambda a,b:np.sign(a)*np.abs(a)**np.clip(np.round(b),0,3),
     'mod':lambda a,b:np.where(np.abs(np.round(b))>=1,np.mod(np.round(a),np.where(np.abs(np.round(b))>=1,np.round(b),1)),0.0)}
UN={'neg':lambda a:-a,'sq':lambda a:a*a,'sqrt':lambda a:np.sqrt(np.abs(a)),'log2':lambda a:np.log2(1+np.abs(a)),
    'fact':lambda a:np.array([math.factorial(int(min(max(round(v),0),8))) for v in a],dtype=float),
    'exp':lambda a:np.exp(np.clip(a,-5,5)),'floor':np.floor,'ceil':np.ceil,'gt1':lambda a:(a>1).astype(float)}
CONSTS=[0.5,1.0,2.0,3.0]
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
        if r<0.15: return random.choice(CONSTS)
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
    y=M[:,9]; pr=np.round(ev(t,M)); return np.mean(pr==y)
def score(t): return fit(t,TR)-0.002*size(t)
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
def evolve(gens=120,pop=400):
    P=[rand_tree(3) for _ in range(pop)]
    for g in range(gens):
        S=sorted(P,key=score,reverse=True); elite=S[:30]
        P=elite+[ (cross(random.choice(elite),random.choice(S[:100])) if random.random()<0.5 else mutate(random.choice(S[:100]))) for _ in range(pop-30)]
        P=[t if size(t)<=25 else rand_tree(3) for t in P]
    return sorted(P,key=score,reverse=True)
random.seed(1); np.random.seed(1)
base=np.mean((np.where(TE[:,0]>1,1,0)+TE[:,2])==TE[:,9])
print(f'судья: старая формула [w≥2]+R на невиданных — {base:.1%}',flush=True)
for rnd in range(1,9):
    t0=time.time(); best=evolve()
    top=best[:20]
    for t in top:
        for b in bricks(t): W[b]+=1          # guide learns which bricks win
    cnt=collections.Counter()
    for t in top:
        for _,s in subtrees(t):
            if isinstance(s,tuple) and 3<=size(s)<=7: cnt[s]+=1
    new=[s for s,c in cnt.most_common(3) if c>=3 and s not in LIB.values()]
    for s in new: LIB[f'N{len(LIB)+1}']=s
    b=best[0]
    print(f'круг {rnd}: на невиданных {fit(b,TE):.1%} (на учебных {fit(b,TR):.1%}), размер {size(b)}, {time.time()-t0:.0f} с',flush=True)
    print('   формула:',show(b),flush=True)
    for k in [k for k,v in LIB.items() if v in new]: print(f'   новое число {k} = {show(LIB[k])}',flush=True)
print('подсказчик (вес кирпичиков):',dict(W.most_common(10)))
