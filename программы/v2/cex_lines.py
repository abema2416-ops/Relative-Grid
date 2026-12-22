# Counterexample to the general conjecture c_k(O) <= 2^(l-1): 16 "canopies" (leg + arm hanging over the base row).
# In one vertical stretch the base cell and the arm above it are chosen independently => 4 outcomes, not 2.
import sys
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch
A,t=12,7                      # arm starts at height A, thickness t; leg height A+t
P=5; N=16                     # module: leg, spacer, counted column, spacer, spacer
def step(st,grp,ax,sg,f,name):
    r=do_stretch(st[0],st[1],grp,ax,sg,f); assert r is not None, name+' недопустимо'
    v={}
    for x,y in r[0]: v[x]=v.get(x,0)+1
    print(f'{name}: клеток {len(r[0])}, склеек {len(r[1])}, разных длин столбиков {len(set(v.values()))}'); return r,sorted(set(v.values()))
st=({(0,0)},set())
st,_=step(st,{(0,0)},0,1,P*N,'1) ряд')
legs={P*i for i in range(N)}
st,_=step(st,{(x,0) for x in legs},1,1,A+t,'2) ножки')
# arms: top t rows of every leg to the right (length 3). One stretch has ONE anchor, so do it honestly:
print('козырьки одним действием невозможны от разных ножек?')
g={(x,y) for x in legs for y in range(A,A+t)}
r=do_stretch(st[0],st[1],g,0,1,3); print('  результат:',None if r is None else 'допустимо')
