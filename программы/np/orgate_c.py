# OR brick again, now with compressions allowed for X: does X find a way home with both blockers in place?
import trap
trap.W, trap.H = 16, 3
from comp import moves_c
F=frozenset({(x,0) for x in range(12,16)})
Y0,Y1=frozenset({(8,0)}),frozenset({(8,1),(8,2)}); Z0,Z1=frozenset({(6,0)}),frozenset({(6,1),(6,2)})
def x_can_reach(Y,Z,depth=8):
    fr={(frozenset({(3,0)}),Y,Z)}; seen=set(fr)
    for d in range(depth):
        nf=set()
        for st in fr:
            for i,t in moves_c(st):
                if i==0 and t not in seen: seen.add(t); nf.add(t)
        if any(t[0]==F for t in nf): return d+1
        fr=nf
        if not fr: return None
    return 'not within %d'%depth
for name,Y,Z in (('Y and Z in place',Y0,Z0),('only Y gone',Y1,Z0),('only Z gone',Y0,Z1),('both gone',Y1,Z1)):
    print('%-17s X gets home: %s' % (name, x_can_reach(Y,Z)))
