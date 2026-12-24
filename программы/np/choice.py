# CHOICE brick (the "или-или" as a gate): C sits on the crossing of two roads.
# P goes up along column 4 (from (4,0) to (4,3..6)), R goes right along row 2 (from (0,2) to (5..10,2)).
# C must leave first, and it can leave in two ways: left (landing on R's road) or up (landing on P's road).
# Then exactly one of P, R can still get home. Stretches only, no flying through bodies.
import trap, itertools
from solid import moves_s
trap.W,trap.H=12,7; trap.FS=(2,3,4,5,6)
C0=frozenset({(4,2)}); P0=frozenset({(4,0)}); R0=frozenset({(0,2)})
PH=frozenset({(4,y) for y in range(3,7)}); RH=frozenset({(x,2) for x in range(5,11)})
def reach_all(st,depth=4):     # every reachable state (all bodies may move), up to depth
    fr={st}; seen={st}
    for d in range(depth):
        nf=set()
        for x in fr:
            for _,y in moves_s(x,False):
                if y not in seen: seen.add(y); nf.add(y)
        fr=nf
    return seen
S=(C0,P0,R0)
allst=reach_all(S)
print('reachable states:', len(allst))
print('P home somewhere:', any(s[1]==PH for s in allst), '| R home somewhere:', any(s[2]==RH for s in allst),
      '| BOTH home at once:', any(s[1]==PH and s[2]==RH for s in allst))
# what C did in states where P is home / where R is home
cp={s[0] for s in allst if s[1]==PH}; cr={s[0] for s in allst if s[2]==RH}
print('C shapes when P is home:', sorted(map(sorted,cp))[:3]); print('C shapes when R is home:', sorted(map(sorted,cr))[:3])
print('C still on the crossing in any of those:', any((4,2) in c for c in cp|cr))
