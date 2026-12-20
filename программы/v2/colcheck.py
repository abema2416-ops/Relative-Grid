# Check: in the class "every stretch takes whole columns" (faithful model, P3+P5 via grid.do_stretch),
# the least number of actions for a plane relief equals [w>1] + R(H).
import sys, itertools
sys.path.insert(0,'.')
from grid import do_stretch
from functools import lru_cache
W,H=int(sys.argv[1]),int(sys.argv[2])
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
def norm(c,g):
    mx=min(p[0] for p in c); my=min(p[1] for p in c)
    C=frozenset((p[0]-mx,p[1]-my) for p in c)
    G=frozenset(tuple(sorted(((a[0]-mx,a[1]-my),(b[0]-mx,b[1]-my)))) for a,b in g)
    return C,G
def inbox(C): return max(p[0] for p in C)<W and max(p[1] for p in C)<H
def moves(C,G):
    cols=sorted({p[0] for p in C})
    for k in range(1,len(cols)+1):
        for S in itertools.combinations(cols,k):
            grp={p for p in C if p[0] in S}
            for ax,maxf in ((0,W),(1,H)):
                for sg in (1,-1):
                    for f in range(2,maxf+1):
                        r=do_stretch(C,set(G),grp,ax,sg,f)
                        if r:
                            n=norm(*r)
                            if inbox(n[0]): yield n
start=norm({(0,0)},set())
dist={start:0}; frontier=[start]; d=0
best={}
while frontier:
    d+=1; nf=[]
    for st in frontier:
        for n in moves(*st):
            if n not in dist: dist[n]=d; nf.append(n)
    frontier=nf
for (C,G),l in dist.items():
    if C in best and best[C]<=l: continue
    best[C]=l
ok=bad=0; badl=[]
for C,l in best.items():
    xs=sorted({p[0] for p in C}); w=len(xs)
    col={}
    for p in C: col.setdefault(p[0],[]).append(p[1])
    if xs!=list(range(w)) or any(sorted(v)!=list(range(len(v))) for v in col.values()): continue
    h=tuple(len(col[x]) for x in xs)
    pred=(1 if w>1 else 0)+R(tuple(sorted(h)))
    if pred==l: ok+=1
    else: bad+=1; badl.append((h,l,pred))
print(f'box {W}x{H}: reliefs reached {ok+bad}, l_col == [w>1]+R: {ok}, mismatches: {bad}', badl[:5])
