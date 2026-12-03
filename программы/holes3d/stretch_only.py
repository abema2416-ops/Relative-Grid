# Usage: python3 stretch_only.py 3x2x2 4
# Stretch-only chains from one cell inside a box: does any reached object have holes (cut count b1 or b2 > 0)?
import itertools, sys
box=tuple(map(int,sys.argv[1].split('x'))); maxd=int(sys.argv[2])

from stretch_check import stretch, counts
def norm(O,S):
    m=[min(c[i] for c in O) for i in range(3)]
    sh=lambda c: tuple(c[i]-m[i] for i in range(3))
    return frozenset(sh(c) for c in O), frozenset(frozenset((sh(a),sh(b))) for a,b in S)
start=(frozenset([(0,0,0)]),frozenset()); seen={start}; frontier=[start]; holes=0; ex=None
for depth in range(maxd):
    nxt=[]
    for (O,S) in frontier:
        Ol=sorted(O); Sl=[tuple(p) for p in S]
        for r in range(1,len(Ol)+1):
            for G in itertools.combinations(Ol,r):
                for ax in range(3):
                    if box[ax]==1: continue
                    for s in (1,-1):
                        for f in range(2,box[ax]+1):
                            res=stretch(Ol,Sl,list(G),ax,s,f)
                            if res is None: continue
                            O2,S2=res
                            if any(max(c[i] for c in O2)-min(c[i] for c in O2)>=box[i] for i in range(3)): continue
                            k=norm(O2,S2)
                            if k in seen: continue
                            seen.add(k); nxt.append(k)
                            b1,b2=counts(list(k[0]),[tuple(p) for p in k[1]])
                            if b1 or b2:
                                holes+=1; ex=ex or k
    frontier=nxt
    print('depth',depth+1,'states',len(seen),'with holes',holes,flush=True)
if ex: print('example',sorted(ex[0]))
