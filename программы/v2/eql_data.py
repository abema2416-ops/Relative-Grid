import pickle, numpy as np
from colcheck_R import R
from emeasure import E
exec(open('model2.py').read())
data=pickle.load(open('solved.pkl','rb'))
rows=[]
for hs,word in data:
    hs=tuple(hs); D=len(set(x for x in hs if x>1))
    rows.append([len(hs), D, R(tuple(sorted(set(hs)))), E(set(hs),7) or 0, max(hs), turns(hs), divpairs(hs), hs.count(1), hs.count(max(hs)), len(word)])
A=np.array(rows,dtype=float); np.save('eql_data.npy',A); print(A.shape, 'пример строки', A[0])
