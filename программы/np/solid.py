# Rule P3 strengthened (Mukhammad: "you cannot fly through a body, even the ghost can't"): a moving cell sweeps
# every cell between where it was and where it lands; none of those may belong to another body.
# Stretches and compressions, both with this sweep check.
import trap
def moves_s(state, allow_comp=True):
    W,H=trap.W,trap.H
    occ={c for b in state for c in b}
    for i,b in enumerate(state):
        others=occ-b
        for ax in (0,1):
            for d in (1,-1):
                for a in range(-1,(W if ax==0 else H)+1):
                    for f in getattr(trap,'FS',(2,3)):
                        for kind in (('s','c') if allow_comp else ('s',)):
                            nb=set(); moved=False; ok=True
                            for c in b:
                                x=c[ax]; beyond = x>=a if d==1 else x<=a
                                if not beyond: nb.add(c); continue
                                moved=True
                                if kind=='s':
                                    lo = a+f*(x-a) if d==1 else a-(f*(a-x)+f-1)
                                    hi = lo+f-1
                                    land=range(lo,hi+1)
                                else:
                                    q = a+(x-a)//f if d==1 else a-((a-x)//f)
                                    land=range(q,q+1)
                                span=range(min(x,min(land)),max(x,max(land))+1)
                                for p in span:   # swept cells
                                    cc=(p,c[1]) if ax==0 else (c[0],p)
                                    if not(0<=cc[0]<W and 0<=cc[1]<H) or cc in others: ok=False; break
                                if not ok: break
                                for p in land: nb.add((p,c[1]) if ax==0 else (c[0],p))
                            nb=frozenset(nb)
                            if ok and moved and nb!=b:
                                yield i, tuple(nb if k==i else s for k,s in enumerate(state))
