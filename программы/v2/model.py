# Small learned scorer (~200 numbers): features of an undo-step (including WHERE columns are), with
# type x feature interactions; trained so the step on a shortest chain gets the top score (softmax).
import numpy as np, math, pickle, random
from math import gcd
from functools import reduce as freduce
TYPES=['U','D','H','HL','T','TL']
def base_feats(h,p,l):
    t=l[0]; mh=max(h); w=len(h)
    f=l[-1]; a=l[2] if t in ('U','D') else 0
    v=[1.0,
       f==2, f==3, f==4, f>=5,
       (t in ('U','D') and a==0), a/mh,
       len(set(p))-len(set(h))<=-2, len(set(p))-len(set(h))==-1, len(set(p))-len(set(h))==0, len(set(p))-len(set(h))>=1,
       max(p)<mh, (w-len(p))/w, len(set(p))==1, sum(p)/sum(h), len(set(p))/max(1,len(p))]
    if t=='U':
        S=l[1]; elig=[i for i in range(w) if h[i]>a]; ok=[i for i in elig if (h[i]-a)%f==0]
        top=h.index(mh); ss=sorted(S)
        v+= [len(S)/max(1,len(elig)), len(S)==len(ok), top in S, ss==list(range(ss[0],ss[-1]+1)), len(S)==w,
             all(h[i]==h[ss[0]] for i in S), freduce(gcd,h)%f==0]
    else: v+=[0]*7
    v+= [ (l[2]/mh) if t in ('T','TL') else 0.0 ]
    return np.array(v,dtype=float)
NB=len(base_feats((2,2),(1,1),('H',0,2)))
def feats(h,p,l):
    b=base_feats(h,p,l); oh=np.zeros(len(TYPES)); oh[TYPES.index(l[0])]=1
    return np.concatenate([b, np.outer(oh,b).ravel()])
DIM=NB+len(TYPES)*NB
