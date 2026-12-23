# Criterion for <=3 stretches and exact counting formulas; checked relief by relief against exhaustive search.
import itertools, math, subprocess, sys
from math import comb
def adj(h,a,b): return any({x,y}=={a,b} for x,y in zip(h,h[1:]))
def crit(h,alpha=False):
    s=sorted(set(h)); D=len(s); n=len(h)
    if D<=2: return True
    def rows():
        for g in (h,h[::-1]):
            if all(x>=y for x,y in zip(g,g[1:])): return [sum(x>=k for x in g) for k in reversed(s)]
    if D==3:
        u,v,w=s
        if u==1: return True                                                        # A
        if w==u*v and not(adj(h,u,w) and adj(h,v,w)): return True                    # B
        if any(e!=u and h.count(e)==1 for e in (h[0],h[-1])): return True            # C edge
        if h.count(w)==1:                                                            # D peak
            i=h.index(w)
            if 0<i<n-1 and len(set(h[:i]))==1 and len(set(h[i+1:]))==1: return True
        if alpha:
            r=rows()
            if r and r[0]*r[1]==r[2]: return True
        return False
    if D==4:
        if s[0]==1 and s[1]*s[2]==s[3] and not(adj(h,s[1],s[3]) and adj(h,s[2],s[3])): return True
        if alpha:
            r=rows()
            if r and r[0]==1 and r[1]*r[2]==r[3]: return True
    return False
P=lambda N:sum(1 for u in range(2,N+1) for v in range(u+1,N+1) if u*v<=N)
t=lambda N:sum(1 for u in range(2,N+1) for v in range(u+1,N+1) if u*v==N)
def A3(n):
    a,b=1,3
    for _ in range(n): a,b=b,2*b+a
    return a
def A4(n):
    a,b=1,4
    for _ in range(n): a,b=b,3*b+2*a
    return a
def B4(n):
    x,y,z=1,1,2                      # letters pq, 1, {p,q}
    for _ in range(n-1): x,y,z=x+y,x+y+z,2*(y+z)
    return x+y+z
def beta(n): return 2*A3(n)-11*2**(n-1)+10
def iota(n):
    s=A4(n)-2*A3(n)-2*3**n+5*2**n-2
    b=B4(n)-(2**n+1)-2*A3(n)-3**n+4*2**n
    return 2*s-b
def F(N): return N+comb(N,2)*(2**N-2)+comb(N-1,2)*(3**N-3*2**N+3)+comb(N-1,3)*(2**(N+1)+2*N-16)+P(N)*(beta(N)+iota(N))
def Fa(N): return F(N)+2*t(N)*(comb(N-1,3)+comb(N,4)-2*P(N))
if __name__=='__main__':
    def load(cmd): return {tuple(map(int,l.split(':')[0].split())) for l in subprocess.run(cmd,capture_output=True,text=True).stdout.splitlines()}
    for N in (4,5,6,7):
        S=load(['./rel_fast16',str(N),str(N),'3']); C={h for h in itertools.product(range(1,N+1),repeat=N) if crit(h)}
        print(f'N={N}: перебор {len(S)}, критерий {len(C)}, формула {F(N)}, расхождений {len(S^C)}',sorted(S^C)[:4],flush=True)
    for N in (8,9):
        S=load(['timeout','200','./rel_fast16',str(N),str(N),'3']); print(f'N={N}: перебор {len(S)}, формула {F(N)}, не подходят под критерий {sum(not crit(h) for h in S)}',flush=True)
    for N in (5,6):
        S=load(['./three_all',str(N),str(N)])|load(['./rel_fast16',str(N),str(N),'2']); C={h for h in itertools.product(range(1,N+1),repeat=N) if crit(h,True)}
        print(f'любые пути, N={N}: перебор {len(S)}, критерий {len(C)}, формула {Fa(N)}, расхождений {len(S^C)}',sorted(S^C)[:4],flush=True)
