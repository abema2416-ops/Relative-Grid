# Model v2: our own domain coefficients added (profile bends, lift-everything-from-a-level, levelling,
# divisibility, ones, share of tallest), with type x feature interactions.
import numpy as np
from math import gcd
from functools import reduce as freduce
TYPES=['U','D','H','HL','T','TL']
def turns(h):
    d=[b-a for a,b in zip(h,h[1:]) if b!=a]
    return sum(1 for x,y in zip(d,d[1:]) if (x>0)!=(y>0))
def divpairs(h):
    v=sorted(set(h)); return sum(1 for i in range(len(v)) for j in range(i+1,len(v)) if v[i]>1 and v[j]%v[i]==0)
def base_feats(h,p,l):
    t=l[0]; mh=max(h); w=len(h); f=l[-1]; a=l[2] if t in ('U','D') else 0
    dd=len(set(p))-len(set(h))
    v=[1.0, f==2, f==3, f==4, f>=5,
       (t in ('U','D') and a==0), a/mh, (t=='U' and a>0),
       dd<=-2, dd==-1, dd==0, dd>=1,
       max(p)<mh, (w-len(p))/w, len(set(p))==1, sum(p)/sum(h), len(set(p))/max(1,len(p)),
       turns(h)-turns(p), turns(p)==0,
       (max(p.count(x) for x in set(p))-max(h.count(x) for x in set(h)))/w,
       divpairs(p)-divpairs(h),
       (p.count(1)-h.count(1))/w,
       h.count(mh)/w]
    if t=='U':
        S=l[1]; elig=[i for i in range(w) if h[i]>a]; ok=[i for i in elig if (h[i]-a)%f==0]
        top=h.index(mh); ss=sorted(S)
        v+=[len(S)/max(1,len(elig)), len(S)==len(ok), top in S, ss==list(range(ss[0],ss[-1]+1)), len(S)==w,
            all(h[i]==h[ss[0]] for i in S), freduce(gcd,h)%f==0, (a>0 and len(S)==len(elig))]
    else: v+=[0]*8
    v+=[(l[2]/mh) if t in ('T','TL') else 0.0]
    return np.array(v,dtype=float)
NB=len(base_feats((2,2),(1,1),('H',0,2)))
def feats(h,p,l):
    b=base_feats(h,p,l); oh=np.zeros(len(TYPES)); oh[TYPES.index(l[0])]=1
    return np.concatenate([b, np.outer(oh,b).ravel()])
DIM=NB+len(TYPES)*NB
