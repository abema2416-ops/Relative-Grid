# From one cell, 3D: try to get more than 2^(k-1) distinct line lengths in k stretches (random beam, keeps rich shapes).
exec(open('shapes.py').read().split("F={'круг'")[0])
import heapq
def potential(C,g):
    # best one-step gain estimate: distinct (length, how the line splits into glued runs)
    best=0
    for ax in range(3):
        L={}
        for p in C: L.setdefault(p[:ax]+p[ax+1:],[]).append(p[ax])
        best=max(best,len({tuple(sorted(v)) for v in L.values()})+3*len({len(v) for v in L.values()})+2*sum(max(v)-min(v)+1>len(v) for v in L.values())**.5)
    return best
def run(seed,K,width,tl):
    random.seed(seed); B=[({(0,0,0)},set())]; t0=time.time(); out=[1]
    for k in range(1,K+1):
        cand={}; mx=0; dl=t0+tl*k/K
        while time.time()<dl:
            C,g=random.choice(B); ax=random.randrange(3); sg=random.choice((1,-1)); f=random.choice((2,3,4,5))
            a=random.choice(sorted({sg*p[ax] for p in C})); U=units(C,g,ax,sg,a); pr=random.random()
            G={p for u in U if random.random()<pr for p in u}
            if not G or min(sg*p[ax] for p in G)!=a: continue
            r=stretch(C,g,G,ax,sg,a,f)
            if not r or len(r[0])>900: continue
            c=max(lines(r[0],i) for i in range(3)); mx=max(mx,c)
            if c>2**(k-1): print('КОНТРПРИМЕР? шаг',k,'длин',c,sorted(r[0]),flush=True); return out+[c]
            key=frozenset(r[0]); cand[key]=(potential(*r),random.random(),r)
        B=[x[2] for x in heapq.nlargest(width,cand.values(),key=lambda t:t[:2])]; out.append(mx)
    return out
for s in range(6): print('запуск',s,'длин по шагам',run(s,5,150,85),'предел 1,1,2,4,8,16',flush=True)
