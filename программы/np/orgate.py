# OR brick, checked. Field 16 x 3. X at (3,0) must reach cells 12..15 of row 0 (two moves).
# Route 1 passes through cell 8, route 2 through cell 6. Blocker Y sits on 8, Z on 6; each can step up and away.
import trap
trap.W, trap.H = 16, 3
from trap import moves
F=frozenset({(x,0) for x in range(12,16)})
Y0,Y1=frozenset({(8,0)}),frozenset({(8,1),(8,2)})
Z0,Z1=frozenset({(6,0)}),frozenset({(6,1),(6,2)})
def x_can_reach(Y,Z,depth=4):          # only X moves, Y and Z frozen where they are
    fr={(frozenset({(3,0)}),Y,Z)}; seen=set(fr)
    for d in range(depth):
        nf=set()
        for st in fr:
            for i,t in moves(st):
                if i==0 and t not in seen: seen.add(t); nf.add(t)
        if any(t[0]==F for t in nf): return d+1
        fr=nf
    return None
for name,Y,Z in (('Y and Z in place',Y0,Z0),('only Y gone',Y1,Z0),('only Z gone',Y0,Z1),('both gone',Y1,Z1)):
    r=x_can_reach(Y,Z)
    print('%-17s X gets home: %s' % (name, 'yes, in %d moves'%r if r else 'no (within 4 moves)'))
