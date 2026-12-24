# Wire test: 3 bodies. A first move X that leads to a dead end only because of all three together:
# every PAIR of bodies (third removed) can still reach its part of the target, but all three cannot.
# Then the conflict travels from one body to another through the middle one.
import random, sys
import trap; trap.W,trap.H=6,3
from trap import moves, reach
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 3)
CELLS=[(x,y) for x in range(trap.W) for y in range(trap.H)]
inst=wires=0; ex=None
for _ in range(int(sys.argv[2]) if len(sys.argv)>2 else 120):
    cells=random.sample(CELLS,3); S=tuple(frozenset([c]) for c in cells); T=S
    for _ in range(4):
        o=list(moves(T))
        if not o: break
        T=random.choice(o)[1]
    if T==S: continue
    L=reach(S,T,5)
    if L is None: continue
    inst+=1
    for i,X in moves(S):
        if reach(X,T,5) is not None: continue
        pairs=all(reach(tuple(X[k] for k in p),tuple(T[k] for k in p),5) is not None for p in ((0,1),(0,2),(1,2)))
        if pairs:
            wires+=1
            if ex is None: ex=(S,T,X,L,i)
print('tasks',inst,'three-body dead ends (no pair is stuck)',wires)
if ex:
    S,T,X,L,i=ex; show=lambda st:[sorted(b) for b in st]
    print('start',show(S)); print('target',show(T),'l =',L); print('bad first move on body',i,'->',show(X))
