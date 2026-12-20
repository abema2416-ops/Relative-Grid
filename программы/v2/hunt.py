import sys, itertools, functools, time
sys.path.insert(0,'.')
from grid import *
@functools.lru_cache(None)
def mparts(n, minf=2):
    res=[(n,)] if n>=minf else []
    f=minf
    while f*f<=n:
        if n%f==0:
            for p in mparts(n//f, f): res.append((f,)+p)
        f+=1
    return tuple(res)
def R_le(vals,budget):
    vals=sorted(vals,reverse=True)
    def rec(i,B):
        if i==len(vals): return True
        for fac in mparts(vals[i]):
            if len(set(fac))<len(fac): continue
            nb=B|set(fac)
            if len(nb)<=budget and rec(i+1,nb): return True
        return False
    return rec(0,frozenset())
def sqfree(n):
    f=2
    while f*f<=n:
        if n%(f*f)==0: return False
        f+=1
    return True
MAXCOL=7
def moves(cells,glues,allow_vert=True,vf=range(2,8),hf=(2,3)):
    out=[]
    # horizontal: prefix-of-rows piece subsets
    for sg in (1,-1):
        anchors={sg*p[0] for p in cells}
        for a in anchors:
            opts=options(cells,glues,0,sg,a)
            opts.sort(key=lambda o:o[0])
            for k in range(1,len(opts)+1):
                G=set().union(*[o[1] for o in opts[:k]])
                if not any(sg*c[0]==a for c in G): continue
                for f in hf:
                    r=do_stretch(cells,glues,G,0,sg,f)
                    if r and len({p[0] for p in r[0]})<=MAXCOL: out.append((r,('H',sg,a,k,f)))
    if allow_vert:
        for a in sorted({p[1] for p in cells}):
            opts=options(cells,glues,1,1,a)
            if len(opts)>MAXCOL: continue
            for k in range(1,len(opts)+1):
                for comb in itertools.combinations(opts,k):
                    G=set().union(*[o[1] for o in comb])
                    if not any(c[1]==a for c in G): continue
                    for f in vf:
                        r=do_stretch(cells,glues,G,1,1,f)
                        if r: out.append((r,('V',a,tuple(o[0] for o in comb),f)))
    return out
def key(r):
    c,g=r; mx=min(p[0] for p in c); my=min(p[1] for p in c)
    return (frozenset((p[0]-mx,p[1]-my) for p in c), frozenset(((a[0]-mx,a[1]-my),(b[0]-mx,b[1]-my)) for a,b in g))
t0=time.time()
start=({(0,0)},set())
layer={key(start):(start,[])}
for d in range(1,4):
    nl={}
    for k,(st,path) in layer.items():
        for r,mv in moves(st[0],st[1],vf=range(2,8) if d>1 else range(2,8)):
            h=heights(r[0])
            if h is None or max(h)>40: continue
            kk=key(r)
            if kk not in nl: nl[kk]=(r,path+[mv])
    layer=nl; print('depth',d,len(layer),round(time.time()-t0),'s',flush=True)
# final step: vertical anchored stretch, computed on heights then verified on grid
found=0; seen=set()
for k,(st,path) in layer.items():
    h=heights(st[0]); dv=len({v for v in h if v>1})
    if 2*dv+1<5: continue
    for r,mv in moves(st[0],st[1],allow_vert=True,vf=range(2,9)):
        h2=heights(r[0])
        if h2 is None: continue
        D=tuple(sorted({v for v in h2 if v>1}))
        if len(D)<5 or D in seen: continue
        seen.add(D)
        if not R_le(D,4):
            found+=1
            if found<=12: print('FOUND 4 actions ->',h2,'distinct',D,'sqfree',all(sqfree(v) for v in D),'chain',path+[mv],flush=True)
print('total distinct final sets with R>4:',found,'time',round(time.time()-t0))
