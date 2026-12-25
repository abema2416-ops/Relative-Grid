# J' at the level of single moves ("legs"), with the leg rule. Every body is a chain of moves:
#   V_x: 2 moves V1->V2.  O(c,l): 2 moves O1->O2.  K_c: 3 moves K1->K2->K3.
#   literal l false under V's route : V2 -> O2      (V's LAST leg crosses O's home)
#   O "used"                         : O2 -> V2      (O's LAST leg crosses V's home)
#   O "unused"                       : K1 -> O1      (O's FIRST leg crosses K's start)
#   K picks literal i                : O_i1 -> K1    (K's FIRST leg crosses O_i's start)
# Claim: some choice of routes gives an acyclic move graph  <=>  formula satisfiable.  Brute force.
import itertools, random
from acyc import sat, acyclic
def feasible(n,cl):
    occ=[(ci,li) for ci in range(len(cl)) for li in range(3)]
    chain=[]
    for x in range(1,n+1): chain.append((('V',x,1),('V',x,2)))
    for o in occ: chain.append((('O',o,1),('O',o,2)))
    for ci in range(len(cl)): chain+= [(('K',ci,1),('K',ci,2)),(('K',ci,2),('K',ci,3))]
    for vals in itertools.product((1,-1),repeat=n):
        for used in itertools.product((0,1),repeat=len(occ)):
            e=list(chain)
            for o,u in zip(occ,used):
                ci,li=o; l=cl[ci][li]; x=abs(l)
                if (vals[x-1]>0)!=(l>0): e.append((('V',x,2),('O',o,2)))
                e.append((('O',o,2),('V',x,2)) if u else (('K',ci,1),('O',o,1)))
            for pick in itertools.product(range(3),repeat=len(cl)):
                if acyclic(e+[(('O',(ci,pick[ci]),1),('K',ci,1)) for ci in range(len(cl))]): return True
    return False
random.seed(11); bad=0; ns=[0,0]
tests=[[(1,1,2),(1,1,-2),(-1,-1,2),(-1,-1,-2)],[(1,1,1),(-1,-1,-1)],[(1,2,2),(-1,2,2),(1,-2,-2),(-1,-2,-2)]]
for _ in range(300):
    m=random.randint(2,4); tests.append([tuple(random.choice((1,-1))*random.randint(1,2) for _ in range(3)) for _ in range(m)])
for cl in tests:
    s=sat(2,cl); a=feasible(2,cl); ns[s]+=1
    if s!=a: bad+=1; print('MISMATCH',cl,s,a)
print('satisfiable',ns[1],'unsatisfiable',ns[0],'mismatches',bad)
