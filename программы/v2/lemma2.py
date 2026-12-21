# Test "lemma 2" in the faithful model (P3+P5): for every admissible stretch O -> O',
#   R(runs(O')) <= R(runs(O)) + 1,
# where runs(O) = set of lengths of maximal vertical runs of cells (any column, glued or not).
import sys, itertools
sys.path.insert(0,'.')
from grid import do_stretch, options
from colcheck_R import R
W,H,D=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
def norm(c,g):
    mx=min(p[0] for p in c); my=min(p[1] for p in c)
    C=frozenset((p[0]-mx,p[1]-my) for p in c)
    G=frozenset(tuple(sorted(((a[0]-mx,a[1]-my),(b[0]-mx,b[1]-my)))) for a,b in g)
    return C,G
def runs(C):
    col={}
    for x,y in C: col.setdefault(x,[]).append(y)
    out=set()
    for ys in col.values():
        ys.sort(); L=1
        for i in range(1,len(ys)):
            if ys[i]==ys[i-1]+1: L+=1
            else: out.add(L); L=1
        out.add(L)
    return tuple(sorted(out))
def moves(C,G):
    for ax in (0,1):
        for sg in (1,-1):
            vals=sorted({sg*(p[1] if ax else p[0]) for p in C})
            for a in vals:
                opts=options(C,set(G),ax,sg,a)
                for k in range(1,len(opts)+1):
                    for S in itertools.combinations(opts,k):
                        grp=set().union(*[s for _,s in S])
                        if not grp or min(sg*(p[1] if ax else p[0]) for p in grp)!=a: continue
                        for f in range(2,(H if ax else W)+1):
                            r=do_stretch(C,set(G),grp,ax,sg,f)
                            if r:
                                n=norm(*r)
                                if max(p[0] for p in n[0])<W and max(p[1] for p in n[0])<H:
                                    yield n,(ax,sg,a,f,len(grp))
start=norm({(0,0)},set()); seen={start}; fr=[start]; viol=[]; trans=0
for d in range(1,D+1):
    nf=[]
    for st in fr:
        r0=R(runs(st[0]))
        for n,mv in moves(*st):
            trans+=1
            r1=R(runs(n[0]))
            if r1>r0+1: viol.append((sorted(st[0]),runs(st[0]),mv,sorted(n[0]),runs(n[0])))
            if n not in seen: seen.add(n); nf.append(n)
    fr=nf
    print(f'depth {d}: states {len(seen)}, transitions checked {trans}, violations {len(viol)}',flush=True)
for v in viol[:5]: print(v)
from grid import heights
def isrel(C): return heights(set(C)) is not None
rv=[v for v in viol if isrel(v[0]) and isrel(v[3])]
print('violations between two reliefs:',len(rv)); [print(v) for v in rv[:3]]
