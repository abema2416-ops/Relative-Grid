# Multiplication-only moves (floor 0, any group of columns): l_mul(t) = min moves from (1,...,1) to t.
# Claim: for squarefree targets, l_mul = biclique partition number of the graph column--prime.
import itertools, random
from functools import lru_cache
PR=[2,3,5,7,11]
def lmul(t):
    n=len(t); start=(1,)*n; seen={start}; fr=[start]; d=0
    while fr:
        if t in fr: return d
        nf=[]
        for v in fr:
            for S in range(1,1<<n):
                cols=[i for i in range(n) if S>>i&1]
                g=0
                for i in cols: g=__import__('math').gcd(g,t[i]//v[i])
                for f in range(2,g+1):
                    if g%f: continue
                    w=list(v)
                    for i in cols: w[i]*=f
                    w=tuple(w)
                    if w not in seen: seen.add(w); nf.append(w)
        fr=nf; d+=1
def bpart(E):  # min partition of edge set E (set of (i,p)) into bicliques, brute force
    E=frozenset(E)
    @lru_cache(None)
    def go(E):
        if not E: return 0
        e=min(E); best=99
        I={i for i,_ in E}; P={p for _,p in E}
        for a in range(1,1<<len(I)):
            A=[x for k,x in enumerate(sorted(I)) if a>>k&1]
            if e[0] not in A: continue
            for b in range(1,1<<len(P)):
                B=[x for k,x in enumerate(sorted(P)) if b>>k&1]
                if e[1] not in B: continue
                bc={(i,p) for i in A for p in B}
                if bc<=E: best=min(best,1+go(E-bc))
        return best
    return go(E)
random.seed(0); bad=0; tested=0
for _ in range(300):
    n=random.randint(2,3); t=[]
    for i in range(n):
        s=[p for p in PR if random.random()<0.5] or [random.choice(PR)]
        t.append(s)
    vals=tuple(__import__('math').prod(s) for s in t)
    E={(i,p) for i,s in enumerate(t) for p in s}
    a,b=lmul(vals),bpart(E); tested+=1
    if a!=b: bad+=1; print('MISMATCH',vals,a,b)
print('tested',tested,'mismatches',bad)
