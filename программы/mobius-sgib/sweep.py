import itertools, math, sys
from mob2 import build, check
import numpy as np
def sq_pts(path):
    return [np.array([(x,y,0),(x+1,y,0),(x+1,y+1,0),(x,y+1,0)],float) for (x,y) in path]
def rotm(axis, ang):
    axis=axis/np.linalg.norm(axis); a=math.cos(ang/2); b,c,d=-axis*math.sin(ang/2)
    return np.array([[a*a+b*b-c*c-d*d,2*(b*c+a*d),2*(b*d-a*c)],[2*(b*c-a*d),a*a+c*c-b*b-d*d,2*(c*d+a*b)],[2*(b*d+a*c),2*(c*d-a*b),a*a+d*d-b*b-c*c]])
def samples(S,n=6):
    o=S[0]; u=S[1]-S[0]; v=S[3]-S[0]
    return [o+u*(i+.5)/n+v*(j+.5)/n for i in range(n) for j in range(n)]
def seg_hits(p,q,S,eps=1e-9):
    o=S[0]; u=S[1]-S[0]; v=S[3]-S[0]; nrm=np.cross(u,v)
    dp=np.dot(p-o,nrm); dq=np.dot(q-o,nrm)
    if dp*dq>eps: return False
    if abs(dp-dq)<eps:
        return False
    t=dp/(dp-dq); x=p+(q-p)*t-o
    a=np.dot(x,u); b=np.dot(x,v)
    return 0.02<a<0.98 and 0.02<b<0.98
def try_order(path, folds, order, side):
    S=sq_pts(path); n=len(S)
    for k in order:
        th=folds[k]
        E=sorted(tuple(int(round(c)) for c in p) for p in S[k] if any(np.allclose(p,q) for q in S[k+1]))
        p0=np.array(E[0]); d=np.array(E[1])-p0
        moving = list(range(k+1,n)) if side==0 else list(range(0,k+1))
        fixed=[i for i in range(n) if i not in moving]
        # sign: build rotates tail by th*90 about d (mob2 convention q[u],q[w]=-q[w],q[u] is +90 about axis)
        sgn = th
        if side==1: sgn=-th  # rotating head the opposite way gives same relative fold
        steps=30; prev={i:samples(S[i]) for i in moving}
        for s in range(1,steps+1):
            R=rotm(d,sgn*math.pi/2*s/steps)
            cur={i:[p0+R@(x-p0) for x in samples(S[i])] for i in moving}
            for i in moving:
                for a,b in zip(prev[i],cur[i]):
                    for j in fixed:
                        if seg_hits(a,b,S[j]): return False
            prev=cur
        R=rotm(d,sgn*math.pi/2)
        for i in moving: S[i]=np.array([p0+R@(x-p0) for x in S[i]])
    return S
def ok(path,folds):
    ks=[k for k,f in enumerate(folds) if f]
    for order in itertools.permutations(ks):
        for sides in itertools.product((0,1),repeat=len(ks)):
            # sides per fold
            S=sq_pts(path); good=True
            res=None
            # apply one by one
            n=len(S)
            for k,sd in zip(order,sides):
                r=try_order_single(S,folds,k,sd)
                if r is None: good=False;break
                S=r
            if good:
                fin=[ [tuple(np.round(p).astype(int)) for p in s] for s in S]
                return order,sides,fin
    return None
def try_order_single(S,folds,k,side):
    n=len(S); th=folds[k]
    E=sorted(tuple(int(round(c)) for c in p) for p in S[k] if any(np.allclose(p,q) for q in S[k+1]))
    p0=np.array(E[0]); d=np.array(E[1])-p0
    moving = list(range(k+1,n)) if side==0 else list(range(0,k+1))
    fixed=[i for i in range(n) if i not in moving]
    sgn = th if side==0 else -th
    steps=40; prev={i:samples(S[i]) for i in moving}
    for s in range(1,steps+1):
        R=rotm(d,sgn*math.pi/2*s/steps)
        cur={i:[p0+R@(x-p0) for x in samples(S[i])] for i in moving}
        for i in moving:
            for a,b in zip(prev[i],cur[i]):
                for j in fixed:
                    if seg_hits(a,b,S[j]): return None
        prev=cur
    R=rotm(d,sgn*math.pi/2)
    return [ (np.array([p0+R@(x-p0) for x in S[i]]) if i in moving else S[i]) for i in range(n)]
if __name__=='__main__':
    for path,folds in [([(0,0),(1,0),(2,0),(3,0),(3,1),(3,2),(2,2)],(1,1,0,1,0,0)),
                       ([(0,0),(1,0),(1,1),(2,1),(3,1),(3,0),(3,-1),(2,-1)],(0,0,1,0,-1,0,0))]:
        r=ok(path,folds)
        tgt=build(path,folds)
        print(path,folds,'sweep ok' if r else 'COLLIDES')
        if r:
            fin=r[2]
            same=all(set(map(tuple,a))==set(b) for a,b in zip(fin,tgt))
            print(' order',r[0],'sides',r[1],'final matches build:',same, 'check:',check(tgt))
