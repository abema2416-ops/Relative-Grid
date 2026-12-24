# Re-check every brick under the strengthened rule, with and without compressions.
import itertools, trap
from solid import moves_s
def bfs_x(start, goal_k, goal, frozen_ok, comp, depth=8):
    fr={start}; seen={start}
    for d in range(depth):
        nf=set()
        for st in fr:
            for i,t in moves_s(st,comp):
                if (frozen_ok or i==goal_k) and t not in seen: seen.add(t); nf.add(t)
        if any(t[goal_k]==goal for t in nf): return d+1
        fr=nf
        if not fr or len(seen)>300000: break
    return None
for comp in (False,True):
    print('=== compressions', 'allowed' if comp else 'not allowed')
    # OR
    trap.W,trap.H=16,3; F=frozenset({(x,0) for x in range(12,16)})
    Y0,Y1=frozenset({(8,0)}),frozenset({(8,1),(8,2)}); Z0,Z1=frozenset({(6,0)}),frozenset({(6,1),(6,2)})
    print('OR :', [ (n, bfs_x((frozenset({(3,0)}),Y,Z),0,F,False,comp)) for n,Y,Z in (('none',Y0,Z0),('Y',Y1,Z0),('Z',Y0,Z1),('both',Y1,Z1))])
    # AND
    trap.W,trap.H=14,1; FX=frozenset({(2,0),(3,0),(4,0)})
    Ys,Yt=frozenset({(2,0)}),frozenset({(6,0),(7,0),(8,0)}); Zs,Zt=frozenset({(4,0)}),frozenset({(10,0),(11,0),(12,0)})
    print('AND:', [ (n, bfs_x((frozenset({(0,0)}),Y,Z),0,FX,False,comp)) for n,Y,Z in (('none',Ys,Zs),('Y',Yt,Zs),('Z',Ys,Zt),('both',Yt,Zt))])
    # FANOUT
    trap.W,trap.H=8,2; Fs=frozenset({(2,0),(2,1)}); Ft=frozenset({(x,y) for x in (4,5,6) for y in (0,1)})
    P=frozenset({(1,0),(2,0)}); Q=frozenset({(1,1),(2,1)})
    for n,Fb in (('F there',Fs),('F gone',Ft)):
        print('FAN:', n, 'P', bfs_x((Fb,frozenset({(0,0)}),frozenset({(0,1)})),1,P,False,comp), 'Q', bfs_x((Fb,frozenset({(0,0)}),frozenset({(0,1)})),2,Q,False,comp))
    # WIRE n=4: only the far end may move first (all bodies may move)
    trap.W,trap.H=14,1; n=4
    S=tuple(frozenset({(2*b,0)}) for b in range(n)); T=tuple(frozenset({(2*b+1,0),(2*b+2,0)}) for b in range(n))
    def reach_all(st,depth=n+3):
        fr={st}; seen={st}
        for d in range(depth+1):
            if T in fr: return d
            nf=set()
            for s in fr:
                for _,t in moves_s(s,comp):
                    if t not in seen: seen.add(t); nf.add(t)
            fr=nf
            if len(seen)>400000: return 'cap'
        return None
    print('WIRE: shortest', reach_all(S), '| good first moves by body:', [sum(1 for i,t in moves_s(S,comp) if i==b and reach_all(t)) for b in range(n)])
