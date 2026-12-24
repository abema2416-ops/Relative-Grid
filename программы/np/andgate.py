# AND brick (hand-made, one row). X can make its move only after BOTH Y and Z have left the cells it needs.
import trap
trap.W, trap.H = 14, 1
from trap import moves, reach
S = (frozenset({(0,0)}), frozenset({(2,0)}), frozenset({(4,0)}))            # X, Y, Z
T = (frozenset({(2,0),(3,0),(4,0)}), frozenset({(6,0),(7,0),(8,0)}), frozenset({(10,0),(11,0),(12,0)}))
show = lambda st: ''.join('XYZ'[k] if any((x,0) in st[k] for k in range(3)) and [(x,0) in st[k] for k in range(3)].index(True)==k else '.' for x in range(14) for k in [next((k for k in range(3) if (x,0) in st[k]), None)] if True) 
def pic(st): return ''.join(next(('XYZ'[k] for k in range(3) if (x,0) in st[k]), '.') for x in range(14))
print('start ', pic(S)); print('target', pic(T)); print('shortest build:', reach(S,T,4))
def xcan(st):   # can X make the move that puts it on 2..4 right now?
    return any(i==0 and t[0]==T[0] for i,t in moves(st))
Yd = next(t for i,t in moves(S) if i==1 and t[1]==T[1]); Zd = next(t for i,t in moves(S) if i==2 and t[2]==T[2])
both = next(t for i,t in moves(Yd) if i==2 and t[2]==T[2])
for name,st in (('nobody moved',S),('only Y moved',Yd),('only Z moved',Zd),('Y and Z moved',both)):
    print('%-14s %s  X can go: %s' % (name, pic(st), xcan(st)))
