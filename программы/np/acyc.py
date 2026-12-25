# Check theorem J by brute force: random 3-SAT formulas -> ACYC; "some choice is acyclic" must equal "formula satisfiable".
import itertools, random
def sat(n,cl): return any(all(any((v[abs(l)-1]>0)==(l>0) for l in c) for c in cl) for v in itertools.product((1,-1),repeat=n))
def acyclic(edges):
    g={}; 
    for a,b in edges: g.setdefault(a,[]).append(b)
    col={}
    def dfs(u):
        col[u]=1
        for w in g.get(u,[]):
            if col.get(w)==1 or (col.get(w) is None and dfs(w)): return True
        col[u]=2; return False
    return not any(col.get(u) is None and dfs(u) for u in list(g))
def acyc_feasible(n,cl):
    for vals in itertools.product((1,-1),repeat=n):          # variable choices
        base=[(('V',abs(l)),('O',ci,li)) for ci,c in enumerate(cl) for li,l in enumerate(c) if (vals[abs(l)-1]>0)!=(l>0)]
        for pick in itertools.product(range(3),repeat=len(cl)):  # clause choices
            e=base+[(('O',ci,pick[ci]),('V',abs(cl[ci][pick[ci]]))) for ci in range(len(cl))]
            if acyclic(e): return True
    return False
if __name__=="__main__":
    random.seed(5); bad=0; ns=[0,0]
    for _ in range(1500):
        n=2; m=random.randint(6,9)
        cl=[tuple(random.choice((1,-1))*random.randint(1,n) for _ in range(3)) for _ in range(m)]
        s=sat(n,cl); a=acyc_feasible(n,cl); ns[s]+=1
        if s!=a: bad+=1; print('MISMATCH',cl,s,a)
    print('formulas: satisfiable',ns[1],'unsatisfiable',ns[0],'mismatches',bad)
