# Learning solver, step 1: on training chains, compare the locally reduced word with an optimal word
# (from the two-ended search) and extract the differing middle pieces as candidate rules (by letter type).
import pickle
exec(open('bidir3.py').read().split('random.seed(7); n=0; rows=[]')[0])
from collections import Counter
def typ(x): return x[0]
def diff(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]: i+=1
    j=0
    while j<min(len(a),len(b))-i and a[-1-j]==b[-1-j]: j+=1
    return a[i:len(a)-j], b[i:len(b)-j]
random.seed(7); n=0; pairs=[]; pat=Counter()
while n<300:
    L_=random.randint(3,6); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(30):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<2 or tuple(hs) not in exact: continue
    n+=1; l=exact[tuple(hs)]
    red=reduce3(word)
    if len(red)==l: continue
    d,opt=bidir(hs)
    if d!=l: continue
    long_,short_=diff(red,opt)
    pairs.append((red,opt)); pat[(tuple(map(typ,long_)),tuple(map(typ,short_)))]+=1
print('учебных пар (застрявший → кратчайший):',len(pairs))
for (lp,sp),c in pat.most_common(12): print(f'  {c:3d} раз: {"·".join(lp)}  →  {"·".join(sp)}')
pickle.dump((pairs,pat),open('learn_pairs.pkl','wb'))
