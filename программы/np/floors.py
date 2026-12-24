# Do floors (h -> a + f(h-a), a>0) ever beat multiplication-only on squarefree targets? Pure numbers, any group.
import itertools, random, math
from check import lmul
def lfl(t,cap):
    n=len(t); start=(1,)*n; seen={start}; fr=[start]
    for d in range(cap+1):
        if t in fr: return d
        if d==cap: return None
        nf=[]
        for v in fr:
            for S in range(1,1<<n):
                cols=[i for i in range(n) if S>>i&1]
                for a in range(0,min(v[i] for i in cols)):
                    f=2
                    while True:
                        w=list(v); ok=True
                        for i in cols:
                            w[i]=a+f*(v[i]-a)
                            if w[i]>t[i]: ok=False
                        if not ok: break
                        w=tuple(w)
                        if w not in seen: seen.add(w); nf.append(w)
                        f+=1
        fr=nf
random.seed(2); PR=[2,3,5,7]; worse=0; n_t=0
for _ in range(150):
    n=random.randint(2,3)
    vals=tuple(math.prod([p for p in PR if random.random()<0.5] or [random.choice(PR)]) for _ in range(n))
    m=lmul(vals); f=lfl(vals,m)
    n_t+=1
    if f is not None and f<m: worse+=1; print('floors win',vals,'mul',m,'floors',f)
print('tested',n_t,'floors better',worse)
