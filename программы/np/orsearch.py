# Search an OR brick: body X (one cell) has two different 2-move routes to the SAME final shape;
# route 1 lands on a cell c1 (not in the final shape) that route 2 never touches, and route 2 on c2 that route 1 never touches.
# Put blocker Y on c1, Z on c2: X can get home if Y OR Z is gone.
import trap
trap.W, trap.H = 16, 1
from trap import moves
x0=3; S=(frozenset({(x0,0)}),)
paths={}
for _,a in moves(S):
    for _,b in moves(a):
        paths.setdefault(b[0],[]).append(a[0])     # final shape -> list of middle shapes
found=None
for F,mids in paths.items():
    for m1 in mids:
        for m2 in mids:
            c1={c for c in m1 if c not in F and c not in m2 and c!=(x0,0)}
            c2={c for c in m2 if c not in F and c not in m1 and c!=(x0,0)}
            if c1 and c2:
                found=(F,m1,m2,min(c1),min(c2)); break
        if found: break
    if found: break
pic=lambda cells: ''.join('#' if (x,0) in cells else '.' for x in range(16))
if found:
    F,m1,m2,c1,c2=found
    print('final ', pic(F)); print('route1', pic(m1), 'uses', c1); print('route2', pic(m2), 'uses', c2)
else: print('none')
