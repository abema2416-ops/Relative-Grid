# Demonstration of the "leg rule": a 2-cycle V<->O is a real contradiction only if each body's LAST move sweeps the
# other's home. If the sweep happens on a first move, interleaving the moves (V1, O1, O2, V2 ...) escapes it.
from movecheck import route_moves, feasible
box=(14,14,3)
# V: start (1,1,0), home 2x2 at x,y in 3..4. O: start (8,8,0), home 2x2 at x,y in 10..11 -> far apart: no interaction
def show(tag,bodies):
    R=[b[2] for b in bodies]
    res=[(ci, feasible(bodies,ci)[0]) for ci in __import__('itertools').product(*[range(len(r)) for r in R])]
    print(tag, res)
V=((1,1,0), frozenset((x,y,0) for x in (3,4) for y in (3,4)))
O=((8,8,0), frozenset((x,y,0) for x in (10,11) for y in (10,11)))
bodies=[(V[0],V[1],route_moves(V[0],V[1],box)),(O[0],O[1],route_moves(O[0],O[1],box))]
show('far apart (always feasible):', bodies)
