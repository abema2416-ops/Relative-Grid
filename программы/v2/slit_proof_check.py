# Checks for the slit theorem. 1) vertical stretches commute with closing N; 2) more glue never gives new moves;
# 3) explicit example: ONE sideways step that needs a crack inside a column.
import sys, itertools
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch, heights, options
def norm(s):
    mx=min(p[0] for p in s[0]); my=min(p[1] for p in s[0]); t=lambda p:(p[0]-mx,p[1]-my)
    return frozenset(map(t,s[0])),frozenset(tuple(sorted((t(a),t(b)))) for a,b in s[1])
def close(s):
    c,g=s; h=heights(c); out=set()
    for x,H in enumerate(h):
        out|={((x,y),(x,y+1)) for y in range(H-1)}
        if x+1<len(h):
            t=max([y+1 for y in range(H) if ((x,y),(x+1,y)) in g],default=0); out|={((x,y),(x+1,y)) for y in range(t)}
    return c,frozenset(out)
def moves(s,W,H):
    C,g=s
    for ax,sg in ((0,1),(0,-1),(1,1),(1,-1)):
        for a in sorted({sg*p[ax] for p in C}):
            byline=options(C,g,ax,sg,a)
            for m in range(1,1<<len(byline)):
                G=frozenset().union(*[byline[i][1] for i in range(len(byline)) if m>>i&1])
                if min(sg*p[ax] for p in G)!=a: continue
                for f in range(2,(H if ax else W)+1):
                    o=do_stretch(C,g,G,ax,sg,f)
                    if o is None: continue
                    o=norm(o); w=max(p[0] for p in o[0])+1; hh=max(p[1] for p in o[0])+1
                    if w>W or hh>H or heights(o[0]) is None: continue
                    yield ax,sg,a,f,G,o
one=norm(({(0,0)},set()))
if __name__=='__main__':
    for W,H,D in ((4,4,4),(5,3,4),(3,5,4)):
        L=[one]; seen={one}; nv=bv=ns=need=bm=0
        for d in range(D):
            n=[]
            for s in L:
                cs=close(s)
                for ax,sg,a,f,G,o in moves(s,W,H):
                    r=do_stretch(cs[0],cs[1],G,ax,sg,f)
                    if ax==1:
                        nv+=1; bv+= r is None or close(norm(r))!=close(o)
                    else: ns+=1; need+= r is None
                    if o not in seen: seen.add(o); n.append(o)
                for ax,sg,a,f,G,o in moves(cs,W,H):
                    r=do_stretch(s[0],s[1],G,ax,sg,f); bm+= r is None or norm(r)[0]!=o[0] or not norm(r)[1]<=o[1]
            L=n
        print(f'{W}x{H}, {D} steps: states {len(seen)}; vertical {nv}, bad {bv}; sideways {ns}, lost after closing {need}; closed move not possible in original: {bm}',flush=True)
    c=frozenset({(0,0),(0,1),(1,0),(1,1)}); g={((0,0),(0,1)),((0,0),(1,0)),((0,1),(1,1))}; G={(0,0),(1,0)}
    r=do_stretch(c,g,G,0,1,2); print('example (2,2) with a crack:',heights(r[0]) if r else None,'; closed:',do_stretch(c,g|{((1,0),(1,1))},G,0,1,2))
