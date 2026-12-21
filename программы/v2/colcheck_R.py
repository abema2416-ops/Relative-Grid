import itertools
from functools import lru_cache
@lru_cache(None)
def R(Hs):
    Hs=sorted(set(h for h in Hs if h>1))
    if not Hs: return 0
    M=max(Hs)
    for r in range(1,len(Hs)+1):
        for fs in itertools.combinations_with_replacement(range(2,M+1),r):
            prods=set()
            for k in range(1,r+1):
                for sub in itertools.combinations(fs,k):
                    p=1
                    for x in sub: p*=x
                    prods.add(p)
            if all(h in prods for h in Hs): return r
    return len(Hs)
