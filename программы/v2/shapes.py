# Doubling on balls, tori, rings, stars, random blobs (2D and 3D). One stretch along axis ax from anchor a:
# units that move together = glued components of {t>0}, plus free cells at t=0. c = number of distinct line lengths.
import itertools, random, time, math, sys
random.seed(7)
def nb(p,q): return sum(abs(a-b) for a,b in zip(p,q))==1
def glue_all(C):
    D=len(next(iter(C))); g=set()
    for p in C:
        for i in range(D):
            q=p[:i]+(p[i]+1,)+p[i+1:]
            if q in C: g.add((p,q))
    return g
def lines(C,ax):
    d={}
    for p in C: d[p[:ax]+p[ax+1:]]=d.get(p[:ax]+p[ax+1:],0)+1
    return len(set(d.values()))
def units(C,g,ax,sg,a):
    par={p:p for p in C if sg*p[ax]>=a}
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for p,q in g:
        if p in par and q in par:
            if p[ax]!=q[ax] or sg*p[ax]>a: par[f(p)]=f(q)
    u={}
    for p in par: u.setdefault(f(p),[]).append(p)
    return list(u.values())
def stretch(C,g,G,ax,sg,a,f):
    R=C-G; new=set(R); im={}; ng=set()
    for p in G:
        t=sg*p[ax]-a; L=[p[:ax]+(sg*(a+f*t+j),)+p[ax+1:] for j in range(f)]
        for q in L:
            if q in R: return None
        new.update(L); im[p]=L
        for u,v in zip(L,L[1:]): ng.add((min(u,v),max(u,v)))
    for p,q in g:
        ok=False
        for x in im.get(p,(p,)):
            for y in im.get(q,(q,)):
                if nb(x,y): ng.add((min(x,y),max(x,y))); ok=True
        if not ok: return None
    return new,ng
def moves(C,g,ax,f,cap):
    for sg in (1,-1):
        for a in sorted({sg*p[ax] for p in C}):
            U=units(C,g,ax,sg,a); base=[u for u in U if min(sg*p[ax] for p in u)==a]
            if len(U)<=9: ch=itertools.chain.from_iterable(itertools.combinations(U,r) for r in range(1,len(U)+1))
            else: ch=([u for u in U if random.random()<pr] for pr in (random.random() for _ in range(cap)))
            for c in ch:
                G={p for u in c for p in u}
                if not G or min(sg*p[ax] for p in G)!=a: continue
                r=stretch(C,g,G,ax,sg,a,f)
                if r: yield r
def ball(D,r): return {p for p in itertools.product(range(-r,r+1),repeat=D) if sum(x*x for x in p)<=r*r+r*0.5}
def torus(R,r): return {(x,y,z) for x in range(-R-r,R+r+1) for y in range(-R-r,R+r+1) for z in range(-r,r+1) if (math.hypot(x,y)-R)**2+z*z<=r*r+0.3}
def ring(R,r): return {(x,y) for x in range(-R-r,R+r+1) for y in range(-R-r,R+r+1) if abs(math.hypot(x,y)-R)<=r}
def blob(D,n):
    C={(0,)*D}
    while len(C)<n:
        p=random.choice(sorted(C)); i=random.randrange(D); s=random.choice((-1,1)); C.add(p[:i]+(p[i]+s,)+p[i+1:])
    return C
def spiral(k):
    x=y=0; C={(0,0)}; d=[(1,0),(0,1),(-1,0),(0,-1)]; L=2
    for i in range(k):
        for _ in range(L): x+=d[i%4][0]; y+=d[i%4][1]; C.add((x,y))
        L+=2 if i%2 else 0
        L+=0
    return C
def spokes(n,r):
    C=set()
    for k in range(n):
        for t in range(r*4+1): C.add((round(t/4*math.cos(2*math.pi*k/n)),round(t/4*math.sin(2*math.pi*k/n))))
    # keep 4-connected
    for (x,y) in list(C):
        if (x+1,y+1) in C and (x+1,y) not in C and (x,y+1) not in C: C.add((x+1,y))
        if (x+1,y-1) in C and (x+1,y) not in C and (x,y-1) not in C: C.add((x+1,y))
    return C
F={'круг':ball(2,5),'шар':ball(3,3),'кольцо':ring(5,1),'тор':torus(4,1),'спираль':spiral(8),'звезда из 8 лучей':spokes(8,6)}
for i in range(12): F[f'клякса 2D №{i+1}']=blob(2,40)
for i in range(6): F[f'клякса 3D №{i+1}']=blob(3,60)
worst=0; t0=time.time()
for name,C in F.items():
    g=glue_all(C); D=len(next(iter(C))); res=[]
    for ax in range(D):
        c0=lines(C,ax); best=0; n=0; t1=time.time()
        for f in (2,3,5):
            for o in moves(C,g,ax,f,150):
                n+=1; best=max(best,lines(o[0],ax))
                if time.time()-t1>6: break
        res.append((c0,best,n)); worst=max(worst,best/c0)
    print(f'{name}: клеток {len(C)}; было→стало длин по осям', ', '.join(f'{a}→{b}' for a,b,_ in res), '; вариантов',sum(r[2] for r in res), '' if all(b<=2*a for a,b,_ in res) else ' <-- БОЛЬШЕ УДВОЕНИЯ',flush=True)
print('наибольший рост за шаг: ×%.2f'%worst, f'{time.time()-t0:.0f}с')
