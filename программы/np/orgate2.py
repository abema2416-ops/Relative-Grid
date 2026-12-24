# OR brick under the strengthened rule, stretches only, checked. Field 10 x 7 (the scene from orsearch2.py, 3 rows higher).
import trap
from solid import moves_s
trap.W,trap.H=10,7; dy=3
X0=frozenset({(1,1+dy)}); F=frozenset({(x,y+dy) for x in (3,4) for y in (2,3)})
Y0=frozenset({(2,1+dy)}); Z0=frozenset({(1,2+dy)})
route_cells={(x,1+dy) for x in range(1,5)}|{(1,y+dy) for y in range(1,4)}|{(x,y+dy) for x in range(1,5) for y in range(1,4)}
def escapes(k,st):     # one-move escapes of blocker k that keep away from X's routes and home
    return [t for i,t in moves_s(st,False) if i==k and not (t[k] & (route_cells|F))]
st0=(X0,Y0,Z0)
Ye=escapes(1,st0); Ze=escapes(2,st0)
print('escape moves: Y', len(Ye), 'Z', len(Ze))
Y1=Ye[0][1]; Z1=Ze[0][2]
def x_home(Y,Z,depth=6):
    fr={(X0,Y,Z)}; seen=set(fr)
    for d in range(depth):
        nf=set()
        for st in fr:
            for i,t in moves_s(st,False):
                if i==0 and t not in seen: seen.add(t); nf.add(t)
        if any(t[0]==F for t in nf): return d+1
        fr=nf
        if not fr: return 'never'
    return 'not within %d'%depth
for name,Y,Z in (('both in place',Y0,Z0),('only Y gone',Y1,Z0),('only Z gone',Y0,Z1),('both gone',Y1,Z1)):
    print('%-14s X gets home: %s'%(name,x_home(Y,Z)))
pic=lambda st: '\n'.join(''.join(next(('XYZ'[k] for k in range(3) if (x,y) in st[k]),'.') for x in range(10)) for y in range(6,-1,-1))
print('start:'); print(pic(st0)); print('Y gone to', sorted(Y1), ' Z gone to', sorted(Z1))
