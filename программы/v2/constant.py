# Stretches only, no unglue. Row; even columns >=2 to height 2; odd columns >=2 to height 2 (seams stay at ground level);
# then any stretches from levels a>=1: neighbours are not glued there, so every column chooses freely.
# Backward plan on heights: t = a+f*(t'-a). Compare a proved scheme (f=3, a=1,2,3) and a beam search over (a,f).
import sys, math, random, time
import numpy as np
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch, heights
def back(T,a,f):
    m=(T>a)&((T-a)%f==0); R=T.copy(); R[m]=a+(T[m]-a)//f; return R
def uniq(T): return np.unique(T)
def base3(T):
    plan=[]
    while T.max()>3:
        for a in (1,2,3):
            R=back(T,a,3)
            if (R!=T).any(): plan.append((a,3)); T=R
    if T.max()==3: plan.append((1,2)); T=back(T,1,2)
    assert T.max()<=2; return plan
def beam(T,K,amax=12,fs=(2,3,4,5)):
    B=[(0,uniq(T),[])]
    while True:
        C={}
        for _,S,p in B:
            for f in fs:
                for a in range(1,min(amax,S.max())+1):
                    R=uniq(back(S,a,f))
                    if len(R)==len(S) and (R==S).all(): continue
                    if R.max()<=2: return p+[(a,f)]
                    k=R.tobytes()
                    if k not in C: C[k]=(float(np.log(R).sum()+2*np.log(R.max())),R,p+[(a,f)])
        B=sorted(C.values(),key=lambda x:x[0])[:K]
def build(h,plan):
    w=len(h); T=np.array(h); dec=[]
    for a,f in plan:
        R=back(T,a,f); dec.append((a,f,set(np.nonzero(R!=T)[0]))); T=R
    s=do_stretch({(0,0)},set(),{(0,0)},0,1,w); n=1
    for par in (0,1):
        G={(x,0) for x in range(par,w,2) if T[x]==2}
        if G: s=do_stretch(*s,G,1,1,2); n+=1; assert s
    for a,f,M in reversed(dec):
        G={(x,y) for x,y in s[0] if x in M and y>=a}
        if not G: continue
        s=do_stretch(*s,G,1,1,f); n+=1; assert s is not None,'шов порвался'
    return n,heights(s[0])==list(h)
random.seed(1)
for N in (6,10,20,40,80):
    ok=0; mx=0
    for _ in range(5):
        h=[random.randint(1,N) for _ in range(N)]
        for pl in (base3(np.array(h)),beam(np.array(h),20)):
            n,good=build(h,pl); ok+=good; mx=max(mx,n)
    print(f'точная модель, N={N}: построено верно {ok}/10, действий не больше {mx}, оценка теоремы {4+3*math.ceil(math.log(N,3))}',flush=True)
print('все высоты 1..N сразу: N, действий (теорема), действий (поиск), делённое на log2 N')
t0=time.time()
for e in range(3,17):
    N=2**e; T=np.arange(1,N+1); a=3+len(base3(T)); K=60 if e<=10 else 12; b=3+len(beam(T,K,amax=12 if e<=12 else 8))
    print(f'{N:6d} {a:3d} {b:3d}   {a/e:.3f}  {b/e:.3f}  ({time.time()-t0:.0f} с)',flush=True)
    if time.time()-t0>380: break
