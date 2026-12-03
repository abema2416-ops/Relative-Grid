# Is the 6-cube ring (2x2x2 without two opposite corners) reachable by stretches only? Then stretch it once more.
import itertools, sys

from stretch_check import stretch, counts, author
def norm(O,S):
    m=[min(c[i] for c in O) for i in range(3)]
    sh=lambda c: tuple(c[i]-m[i] for i in range(3))
    O2=frozenset(sh(c) for c in O); S2=frozenset(frozenset((sh(a),sh(b))) for a,b in S)
    return O2,S2
start=(frozenset([(0,0,0)]),frozenset())
seen={start:[]}; frontier=[start]
for depth in range(4):
    nxt=[]
    for (O,S) in frontier:
        Ol=list(O); Sl=[tuple(p) for p in S]
        for r in range(1,len(Ol)+1):
            for G in itertools.combinations(Ol,r):
                for ax in range(3):
                    for s in (1,-1):
                        res=stretch(Ol,Sl,list(G),ax,s,2)
                        if res is None: continue
                        O2,S2=res
                        if any(max(c[i] for c in O2)-min(c[i] for c in O2)>1 for i in range(3)): continue
                        k=norm(O2,S2)
                        if k not in seen:
                            seen[k]=seen[(O,S)]+[(sorted(G),ax,s)]; nxt.append(k)
    frontier=nxt
target=frozenset([(0,0,1),(0,1,0),(0,1,1),(1,0,0),(1,0,1),(1,1,0)])
hits=[(k,v) for k,v in seen.items() if k[0]==target]
print('states in 2x2x2:',len(seen),' ring reached:',len(hits))
for k,v in hits[:3]:
    print(' glues',len(k[1]),'chain',v,' cut b1,b2',counts(list(k[0]),[tuple(p) for p in k[1]]))
# The ring with all six gluings (the sixth needs beta_+): no hole, all cubes touch the centre point (1,1,1).
ring=sorted(target); S6=[(a,b) for a in ring for b in ring if a<b and sum(abs(a[i]-b[i]) for i in range(3))==1]
print('six gluings:',len(S6),' cut b1,b2',counts(ring,S6),' by pieces',author(ring,S6))
G=[c for c in ring if c!=(0,1,1)]
O2,S2=stretch(ring,S6,G,0,1,3)
print('after stretching all cubes but (0,1,1) by 3 along x: cut b1,b2',counts(O2,S2),' by pieces',author(O2,S2))
