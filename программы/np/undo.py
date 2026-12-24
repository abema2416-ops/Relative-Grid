# Mukhammad's rule: going back is allowed ONLY exactly by the journal (undo a body's own last stretch),
# not by any free compression. State keeps each body's history. Check the wire and the OR brick with a budget.
import trap
from solid import moves_s
def moves_u(state):          # state = tuple of (shape, history-tuple)
    shapes=tuple(s for s,_ in state)
    for i,t in moves_s(shapes,False):
        yield tuple((t[k], state[k][1]+(state[k][0],)) if k==i else state[k] for k in range(len(state)))
    occ={c for s in shapes for c in s}
    for i,(s,h) in enumerate(state):
        if h:
            prev=h[-1]
            if not (prev & (occ-s)):      # the old shape is free again (no other body there)
                yield tuple((prev,h[:-1]) if k==i else state[k] for k in range(len(state)))
def shortest(S,T,depth):
    st0=tuple((s,()) for s in S); fr={st0}; seen={st0}
    for d in range(depth+1):
        if any(tuple(s for s,_ in x)==T for x in fr): return d
        nf=set()
        for x in fr:
            for y in moves_u(x):
                if y not in seen: seen.add(y); nf.add(y)
        fr=nf
        if len(seen)>500000: return 'cap'
    return None
# wire, 4 bodies
trap.W,trap.H=14,1; n=4
S=tuple(frozenset({(2*b,0)}) for b in range(n)); T=tuple(frozenset({(2*b+1,0),(2*b+2,0)}) for b in range(n))
print('WIRE with journal-undo: shortest build', shortest(S,T,n+4))
st0=tuple((s,()) for s in S)
for b in range(n):
    firsts=[y for y in moves_u(st0) if y[b][0]!=st0[b][0]]
    best=None
    for y in firsts:
        fr={y}; seen={y}; d=1; got=None
        while d<=n+4 and got is None:
            if any(tuple(s for s,_ in x)==T for x in fr): got=d; break
            nf=set()
            for x in fr:
                for z in moves_u(x):
                    if z not in seen: seen.add(z); nf.add(z)
            fr=nf; d+=1
        if got is not None and (best is None or got<best): best=got
    print('  first move by body %s: best total = %s' % ('ABCD'[b], best))
