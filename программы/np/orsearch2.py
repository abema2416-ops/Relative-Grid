# New OR brick under the strengthened rule (no flying through bodies), stretches only.
# Find: X (one cell) has two routes (1-2 moves) to the SAME final shape whose swept cells differ:
# a cell c1 swept only by route 1 and a cell c2 swept only by route 2 (neither in the final shape nor X's start).
import trap, itertools
from solid import moves_s
W,H=10,4; trap.W,trap.H=W,H
def swept(a,b):   # cells covered between shape a and shape b along the move (approx: bounding box per row/col of union)
    return set(b)|set(a)
x0=(1,1)
S=(frozenset({x0}),)
routes={}
for _,a in moves_s(S,False):
    routes.setdefault(a[0],[]).append((a[0],))           # 1-move routes
    for _,b in moves_s(a,False):
        routes.setdefault(b[0],[]).append((a[0],b[0]))
def cells_used(route,start):
    used=set(); prev=start
    for sh in route:
        xs=[c for c in prev|sh]
        # sweep: every cell on straight segments between prev and sh in each row/column
        rows={}
        for (x,y) in prev|sh: rows.setdefault(y,[]).append(x)
        cols={}
        for (x,y) in prev|sh: cols.setdefault(x,[]).append(y)
        for y,v in rows.items(): used|={(x,y) for x in range(min(v),max(v)+1)}
        for x,v in cols.items(): used|={(x,y) for y in range(min(v),max(v)+1)}
        prev=sh
    return used
best=None
for F,rs in routes.items():
    for r1,r2 in itertools.combinations(rs,2):
        u1,u2=cells_used(r1,S[0]),cells_used(r2,S[0])
        c1=u1-u2-F-{x0}; c2=u2-u1-F-{x0}
        if c1 and c2:
            cand=(len(F),F,r1,r2,min(c1),min(c2))
            if best is None or cand[0]<best[0]: best=cand
pic=lambda cells,mark={}: '\n'.join(''.join(mark.get((x,y),'#' if (x,y) in cells else '.') for x in range(W)) for y in range(H-1,-1,-1))
if best:
    _,F,r1,r2,c1,c2=best
    print('final shape:'); print(pic(F)); print('route 1:',[sorted(s) for s in r1],'needs',c1); print('route 2:',[sorted(s) for s in r2],'needs',c2)
else: print('none')
