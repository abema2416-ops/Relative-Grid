# Theorem J' (version made for bodies): every arc comes from ONE body's own route choice.
#  V_x routes: "true"/"false"; the route that makes literal l false gives V->O(c,l)   (V's road crosses O's home)
#  O(c,l) routes: "used" gives O->V (O's road crosses V's home); "unused" gives K_c->O (O's road crosses K's start)
#  K_c routes: one per literal i, gives O(c,i)->K_c (K's road crosses O's start)
# Claim: some choice of routes has no cycle  <=>  formula satisfiable. Brute force, full cycle search.
import itertools, random
from acyc import sat, acyclic
def feasible(n,cl):
    occ=[(ci,li) for ci in range(len(cl)) for li in range(3)]
    for vals in itertools.product((1,-1),repeat=n):
        for used in itertools.product((0,1),repeat=len(occ)):
            u=dict(zip(occ,used)); e=[]
            for (ci,li) in occ:
                l=cl[ci][li]; V=('V',abs(l)); O=('O',ci,li); K=('K',ci)
                if (vals[abs(l)-1]>0)!=(l>0): e.append((V,O))
                e.append((O,V) if u[(ci,li)] else (K,O))
            for pick in itertools.product(range(3),repeat=len(cl)):
                if acyclic(e+[(('O',ci,pick[ci]),('K',ci)) for ci in range(len(cl))]): return True
    return False
random.seed(9); bad=0; ns=[0,0]
for _ in range(400):
    n=2; m=random.randint(2,4)
    cl=[tuple(random.choice((1,-1))*random.randint(1,n) for _ in range(3)) for _ in range(m)]
    s=sat(n,cl); a=feasible(n,cl); ns[s]+=1
    if s!=a: bad+=1; print('MISMATCH',cl,s,a)
# a few forced-unsat formulas: all 8 sign patterns over x1,x2 with a repeated literal
uns=[[(1,1,2),(1,1,-2),(-1,-1,2),(-1,-1,-2)]]
for cl in uns:
    s=sat(2,cl); a=feasible(2,cl); ns[s]+=1
    if s!=a: bad+=1; print('MISMATCH',cl,s,a)
print('satisfiable',ns[1],'unsatisfiable',ns[0],'mismatches',bad)
