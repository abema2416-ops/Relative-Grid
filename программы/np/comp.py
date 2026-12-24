# Moves with compressions (general system): besides stretches, a body may compress: cells beyond the floor a
# go to a + floor((x-a)/f) (blocks of f cells merge into one). Rule P3 as before.
import trap
def moves_c(state):
    yield from trap.moves(state)
    W,H=trap.W,trap.H
    occ={c for b in state for c in b}
    for i,b in enumerate(state):
        others=occ-b
        for ax in (0,1):
            for d in (1,-1):
                for a in range(-1,(W if ax==0 else H)+1):
                    for f in (2,3):
                        nb=set(); moved=False
                        for c in b:
                            x=c[ax]; beyond = x>=a if d==1 else x<=a
                            if not beyond: nb.add(c); continue
                            moved=True
                            q = a+(x-a)//f if d==1 else a-((a-x)//f)
                            nb.add((q,c[1]) if ax==0 else (c[0],q))
                        nb=frozenset(nb)
                        if moved and nb!=b and not (nb & others) and all(0<=c[0]<W and 0<=c[1]<H for c in nb):
                            yield i, tuple(nb if k==i else s for k,s in enumerate(state))
