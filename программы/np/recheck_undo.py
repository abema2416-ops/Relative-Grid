# AND, OR (new), FANOUT under "stretches + undo only by the journal". Blockers frozen; only the tested body moves.
import trap
from undo import moves_u
def home(start, k, goal, depth=8):
    st0=tuple((s,()) for s in start); fr={st0}; seen={st0}
    for d in range(depth):
        nf=set()
        for x in fr:
            for y in moves_u(x):
                if all(y[j][0]==x[j][0] for j in range(len(x)) if j!=k) and y not in seen: seen.add(y); nf.add(y)
        if any(y[k][0]==goal for y in nf): return d+1
        fr=nf
        if not fr: return 'never'
    return 'not within %d'%depth
trap.W,trap.H=14,1
FX=frozenset({(2,0),(3,0),(4,0)}); Ys,Yt=frozenset({(2,0)}),frozenset({(6,0),(7,0),(8,0)}); Zs,Zt=frozenset({(4,0)}),frozenset({(10,0),(11,0),(12,0)})
print('AND   :', [(n,home((frozenset({(0,0)}),Y,Z),0,FX)) for n,Y,Z in (('none',Ys,Zs),('Y',Yt,Zs),('Z',Ys,Zt),('both',Yt,Zt))])
trap.W,trap.H=10,7; dy=3
X0=frozenset({(1,1+dy)}); F=frozenset({(x,y+dy) for x in (3,4) for y in (2,3)})
Y0,Y1=frozenset({(2,1+dy)}),frozenset({(5,4),(6,4)}); Z0,Z1=frozenset({(1,2+dy)}),frozenset({(5,5),(6,5),(7,5)})
print('OR    :', [(n,home((X0,Y,Z),0,F)) for n,Y,Z in (('none',Y0,Z0),('Y',Y1,Z0),('Z',Y0,Z1),('both',Y1,Z1))])
trap.W,trap.H=8,2; Fs=frozenset({(2,0),(2,1)}); Ft=frozenset({(x,y) for x in (4,5,6) for y in (0,1)})
P=frozenset({(1,0),(2,0)}); Q=frozenset({(1,1),(2,1)})
for n,Fb in (('F there',Fs),('F gone',Ft)):
    st=(Fb,frozenset({(0,0)}),frozenset({(0,1)}))
    print('FANOUT:', n, 'P', home(st,1,P), 'Q', home(st,2,Q))
