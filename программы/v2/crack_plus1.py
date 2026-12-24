# Lemma candidate "a crack saves at most one action": compare true l (cracks allowed)
# with l when every crack is glued at once (crack_types W H 6 1 1).
# N=6: truth rg66.txt; N=7: truth s7_5.txt (slit rule, exact up to 5; absent = 6).
import itertools, collections, sys
def load(f): return {tuple(map(int,l.split(':')[0].split())):int(l.split(':')[1]) for l in open(f) if ':' in l}
for n,truth,healed,miss in ((6,'rg66.txt','ct6_11_d6.txt',None),(7,'s7_5.txt','ct7_11_d6.txt',6)):
    T=load(truth); P=load(healed); c=collections.Counter()
    for h in itertools.product(range(1,n+1),repeat=n):
        t=T.get(h,miss); c[P[h]-t]+=1
    print(n, dict(c))
