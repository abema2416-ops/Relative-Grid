import itertools, sys
from functools import lru_cache
from collections import Counter
@lru_cache(None)
def R(H):
    H=sorted(set(h for h in H if h>1))
    if not H: return 0
    M=max(H)
    for r in range(1,len(H)+1):
        for fs in itertools.combinations_with_replacement(range(2,M+1),r):
            prods=set()
            for k in range(1,r+1):
                for sub in itertools.combinations(fs,k):
                    p=1
                    for x in sub: p*=x
                    prods.add(p)
            if all(h in prods for h in H): return r
    return len(H)
for f,W,D in [('r36.txt',3,4),('r45.txt',4,4),('r47_rel4.txt',4,4)]:
    d={}
    for l in open(f):
        a,b=l.split(':'); h=tuple(map(int,a.split()))
        if len(h)==W: d[h]=int(b)
    Hm=max(max(h) for h in d)
    c=Counter()
    ex=[]
    for h in itertools.product(range(1,Hm+1),repeat=W):
        r=R(tuple(sorted(h)))
        if 1+r>D and h not in d: continue   # unknown
        l=d.get(h,None)
        if l is None: c['l>D']+=1; continue
        k='l=R' if l==r else ('l=R+1' if l==r+1 else ('l<R' if l<r else 'l>R+1'))
        c[k]+=1
        if k in ('l<R','l>R+1') and len(ex)<12: ex.append((h,l,r))
    print(f,dict(c),ex)
