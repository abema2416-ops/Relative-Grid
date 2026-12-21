import pickle, numpy as np
from math import gcd
from functools import reduce
from colcheck_R import R
from emeasure import E
exec(open('model2.py').read())
data=pickle.load(open('solved.pkl','rb'))
rows=[]
for hs,word in data:
    hs=tuple(hs); D=len(set(x for x in hs if x>1)); mh=max(hs)
    blocks=1+sum(1 for a,b in zip(hs,hs[1:]) if a!=b)
    steps=blocks-1
    edge=float(hs[0]==mh or hs[-1]==mh)
    mono=float(all(a<=b for a,b in zip(hs,hs[1:])) or all(a>=b for a,b in zip(hs,hs[1:])))
    g=float(reduce(gcd,[x for x in hs if x>1],0)>1)
    rows.append([len(hs),D,R(tuple(sorted(set(hs)))),E(set(hs),7) or 0,mh,turns(hs),divpairs(hs),hs.count(1),hs.count(mh),
                 blocks,steps,edge,mono,g,len(word)])
A=np.array(rows,dtype=float); np.save('eql_data2.npy',A); print(A.shape)
