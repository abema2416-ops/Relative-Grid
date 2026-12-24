import trap
trap.W, trap.H = 16, 3
from comp import moves_c
F=frozenset({(x,0) for x in range(12,16)}); Y0=frozenset({(8,0)}); Z0=frozenset({(6,0)})
start=(frozenset({(3,0)}),Y0,Z0); par={start:None}; fr=[start]
for d in range(3):
    nf=[]
    for st in fr:
        for i,t in moves_c(st):
            if i==0 and t not in par: par[t]=st; nf.append(t)
    fr=nf
end=next(t for t in par if t[0]==F); path=[]
while end: path.append(end); end=par[end]
for st in reversed(path):
    print(''.join(next(('XYZ'[k] for k in range(3) if (x,0) in st[k]), '.') for x in range(16)))
