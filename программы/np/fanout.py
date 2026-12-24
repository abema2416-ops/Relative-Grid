# FANOUT brick (hand-made, field 8 x 2): one body F holds the way for two bodies P and Q at once.
# When F leaves, BOTH can go (the signal is copied to two places).
import trap
trap.W, trap.H = 8, 2
from trap import moves, reach
S = (frozenset({(2,0),(2,1)}), frozenset({(0,0)}), frozenset({(0,1)}))                  # F, P, Q
T = (frozenset({(x,y) for x in (4,5,6) for y in (0,1)}), frozenset({(1,0),(2,0)}), frozenset({(1,1),(2,1)}))
def pic(st): return '\n'.join(''.join(next(('FPQ'[k] for k in range(3) if (x,y) in st[k]), '.') for x in range(8)) for y in (1,0))
print('start\n'+pic(S)); print('target\n'+pic(T)); print('shortest build:', reach(S,T,4))
can=lambda st,k: any(i==k and t[k]==T[k] for i,t in moves(st))
Fd = next(t for i,t in moves(S) if i==0 and t[0]==T[0])
for name,st in (('F still there',S),('F has left',Fd)):
    print('%-14s P can go: %-5s Q can go: %s' % (name, can(st,1), can(st,2)))
Pd = next(t for i,t in moves(Fd) if i==1 and t[1]==T[1])
print('F left, P went: Q can still go:', can(Pd,2))
