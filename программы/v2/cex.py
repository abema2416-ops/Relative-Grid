# Candidate counterexample to the conjecture l_alpha >= R(H), checked step by step in the faithful model (P3 + P5).
import sys
sys.path.insert(0,'.')
from grid import do_stretch, heights
from colcheck_R import R
C={(0,0)}; G=set()
def step(name, grp, ax, sg, f):
    global C,G
    r=do_stretch(C,G,grp,ax,sg,f)
    assert r is not None, name+' REFUSED'
    C,G=r; print(f'{name:45s} heights {heights(C)}')
order=[2,3,6,5,10,15]                    # target heights, left to right
step('1: row of 6 (x-stretch x6)', set(C), 0, 1, 6)
col=lambda xs:{p for p in C if p[0] in xs}
step('2: columns {2,6,10} x2 from the ground', col([i for i,h in enumerate(order) if h%2==0]), 1, 1, 2)
step('3: columns {3,6,15} x3 from the ground', col([i for i,h in enumerate(order) if h%3==0]), 1, 1, 3)
step('4: columns {5,10,15} x5 from the ground', col([i for i,h in enumerate(order) if h%5==0]), 1, 1, 5)
H4=heights(C); print('after 4 actions: R(H) =',R(tuple(sorted(set(H4)))))
step('5: every cell with y>=1, x2 upward', {p for p in C if p[1]>=1}, 1, 1, 2)
H5=heights(C); print('after 5 actions: heights',H5,' R(H) =',R(tuple(sorted(set(H5)))))
