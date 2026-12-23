# Figures with holes, small boxes: least number of stretches that lay out the cell set (glue then closes the hole: +1).
import sys,itertools,time; sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch,options
from collections import Counter,defaultdict
W,H,D,TL=[int(a) for a in sys.argv[1:5]]
def norm(s):
    mx=min(p[0] for p in s[0]); my=min(p[1] for p in s[0]); t=lambda p:(p[0]-mx,p[1]-my)
    return frozenset(map(t,s[0])),frozenset(tuple(sorted((t(a),t(b)))) for a,b in s[1])
def holes(C):
    free={(x,y) for x in range(-1,W+1) for y in range(-1,H+1)}-set(C); n=0
    while free:
        st=[free.pop()]
        while st:
            x,y=st.pop()
            for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if q in free: free.remove(q); st.append(q)
        n+=1
    return n-1
s=norm(({(0,0)},set())); L=[s]; seen={s}; best={s[0]:0}; t0=time.time()
for d in range(1,D+1):
    nl=[]
    for s in L:
        if time.time()-t0>TL: break
        for ax,sg in ((0,1),(0,-1),(1,1),(1,-1)):
            vals=sorted({sg*p[ax] for p in s[0]})
            for a in vals:
                op=[o for _,o in options(s[0],s[1],ax,sg,a)]
                if len(op)>9: continue
                for r in range(1,len(op)+1):
                    for c in itertools.combinations(op,r):
                        G=frozenset().union(*c)
                        if min(sg*p[ax] for p in G)!=a: continue
                        for f in range(2,(H if ax else W)+1):
                            o=do_stretch(s[0],s[1],G,ax,sg,f)
                            if o is None: break
                            o=norm(o)
                            if max(p[0] for p in o[0])>=W or max(p[1] for p in o[0])>=H: break
                            if o not in seen: seen.add(o); nl.append(o); best.setdefault(o[0],d)
    else:
        L=nl; g=defaultdict(Counter)
        for C,l in best.items(): g[holes(C)][l]+=1
        print(f'{W}x{H} глубина {d}: состояний {len(nl)};', {k:dict(sorted(v.items())) for k,v in sorted(g.items())},flush=True); continue
    print('время вышло на глубине',d); break
for (w,h) in [(3,3),(4,3),(5,3),(4,4),(5,4)]:
    R=frozenset((x,y) for x in range(w) for y in range(h) if x in(0,w-1) or y in(0,h-1))
    if R in best: print(f'рамка {w}x{h}: растяжений {best[R]}, со склейкой {best[R]+1}')
