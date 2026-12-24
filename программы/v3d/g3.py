# 3D version of the faithful grid model (same rules as py/grid.py: tail rule, P3 no overlap, P5 every glue kept).
# cells (x,y,z), z = height. Relief: base fills a rectangle from (0,0), every column solid from z=0.
import itertools, math, time, sys, random, collections
def adj(a,b): return sum(abs(i-j) for i,j in zip(a,b))==1
def do_stretch(cells,glues,G,ax,sg,f):
    a=min(sg*p[ax] for p in G); R=cells-G; nc=set(R); ng=set(); img={}
    for p in G:
        t=sg*p[ax]-a; L=[]
        for j in range(f):
            q=list(p); q[ax]=sg*(a+f*t+j); P=tuple(q)
            if P in R: return None
            L.append(P)
        for j in range(f-1): ng.add(tuple(sorted((L[j],L[j+1]))))
        nc.update(L); img[p]=L
    for e1,e2 in glues:
        P=img.get(e1,[e1]); Q=img.get(e2,[e2]); ok=False
        for x in P:
            for y in Q:
                if adj(x,y): ng.add(tuple(sorted((x,y)))); ok=True
        if not ok: return None
    return frozenset(nc),frozenset(ng)
def norm(s):
    c,g=s; m=[min(p[i] for p in c) for i in range(3)]; t=lambda p:tuple(p[i]-m[i] for i in range(3))
    return frozenset(map(t,c)),frozenset(tuple(sorted((t(a),t(b)))) for a,b in g)
def relief(c):
    X=max(p[0] for p in c)+1; Y=max(p[1] for p in c)+1; H={}
    for x,y,z in c: H[(x,y)]=H.get((x,y),0)+1
    if len(H)!=X*Y: return None
    for (x,y),h in H.items():
        if any((x,y,z) not in c for z in range(h)): return None
    return tuple(tuple(H[(x,y)] for y in range(Y)) for x in range(X))
def options(c,g,ax,sg,a):
    lines=collections.defaultdict(list)
    for p in c: lines[tuple(v for i,v in enumerate(p) if i!=ax)].append(p)
    res=[]
    for ln,ps in lines.items():
        ps.sort(key=lambda p:sg*p[ax]); cur=[ps[0]]; segs=[]
        for p in ps[1:]:
            if sg*p[ax]==sg*cur[-1][ax]+1 and tuple(sorted((cur[-1],p))) in g: cur.append(p)
            else: segs.append(cur); cur=[p]
        segs.append(cur)
        for s in segs:
            u,v=sg*s[0][ax],sg*s[-1][ax]
            if u<=a<=v: res.append((True,frozenset(p for p in s if sg*p[ax]>=a)))
            elif u>a: res.append((False,frozenset(s)))
    return res
def succ(s,box,cap=18,stat=None):
    c,g=s; out=collections.defaultdict(set)
    for ax in range(3):
        for sg in (1,-1):
            for a in sorted({sg*p[ax] for p in c}):
                op=options(c,g,ax,sg,a); anch=[o for t,o in op if t]; rest=[o for t,o in op if not t]
                if not anch: continue
                if len(anch)+len(rest)>cap:
                    if stat is not None: stat['skipped']+=1
                    continue
                for ma in range(1,1<<len(anch)):
                    A=frozenset().union(*[anch[i] for i in range(len(anch)) if ma>>i&1])
                    for mr in range(1<<len(rest)):
                        G=A.union(*[rest[i] for i in range(len(rest)) if mr>>i&1])
                        for f in range(2,box[ax]+1):
                            o=do_stretch(c,g,G,ax,sg,f)
                            if o is None: continue
                            o=norm(o)
                            if any(max(p[i] for p in o[0])>=box[i] for i in range(3)): break
                            r=relief(o[0])
                            if r is None: continue
                            out['side' if ax<2 else 'up'].add(o)
    return out
