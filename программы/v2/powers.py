# Family b^0,b^1,...,b^n (ascending): row of n+1 cells, then for each bit k lift the columns whose index has bit k
# from the ground by b^(2^k). Replayed in the faithful model (P3: no overlap, P5: seams never tear).
import sys,itertools
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch
def build(b,n):
    r=({(0,0)},set()); r=do_stretch(r[0],r[1],{(0,0)},0,1,n+1); steps=1; k=0
    while (1<<k)<=n:
        S={i for i in range(n+1) if i>>k&1}
        r=do_stretch(r[0],r[1],{p for p in r[0] if p[0] in S},1,1,b**(1<<k))
        if r is None: return None,k
        steps+=1; k+=1
    C=r[0]; h=[sum(1 for p in C if p[0]==i) for i in range(n+1)]
    ok=all((i,y) in C for i in range(n+1) for y in range(h[i]))
    return steps,h==[b**i for i in range(n+1)] and ok
for b,N in ((2,13),(3,8),(5,5),(10,4)): print('b =',b,[(n,)+build(b,n) for n in range(1,N+1)])
# negative control: highest bit first must tear seams
def bad(b,n):
    r=do_stretch({(0,0)},set(),{(0,0)},0,1,n+1)
    for k in reversed(range(n.bit_length())):
        S={i for i in range(n+1) if i>>k&1}; r=do_stretch(r[0],r[1],{p for p in r[0] if p[0] in S},1,1,b**(1<<k))
        if r is None: return 'порвался шов'
    return 'прошло'
print('обратный порядок битов, n=3:',bad(2,3))
# which steps relief->relief are possible sideways? test the "shelf fill" (2,1,2)->(2,2,2)
C={(0,0),(1,0),(2,0),(0,1),(2,1)}; G={((0,0),(1,0)),((1,0),(2,0)),((0,0),(0,1)),((2,0),(2,1))}
r=do_stretch(C,G,{(0,1)},0,1,2); print('заполнение полки (2,1,2):',None if r is None else sorted(r[0]))
