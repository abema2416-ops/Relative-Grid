# How many crack levels can one column get on relief paths, and how many "cut choices" does that give?
from g3 import *
box=tuple(int(x) for x in sys.argv[1:4]); D=int(sys.argv[4]); TL=float(sys.argv[5])
def crack_levels(c,g):
    out={}
    for x,y,z in c:
        if (x,y,z+1) in c and ((x,y,z),(x,y,z+1)) not in g: out.setdefault((x,y),set()).add(z+1)
    return out
one=(frozenset({(0,0,0)}),frozenset()); L=[one]; seen={one}; t0=time.time()
for d in range(1,D+1):
    n=[]; mx=0; ex=None; tot=collections.Counter()
    for s in L:
        if time.time()-t0>TL: break
        for k,v in succ(s,box).items():
            for o in v:
                if o in seen: continue
                seen.add(o); n.append(o)
                cl=crack_levels(*o); m=max((len(v) for v in cl.values()),default=0); tot[m]+=1
                if m>mx: mx=m; ex=(relief(o[0]),{k:sorted(v) for k,v in cl.items()})
    L=n; print(f'steps {d}: new reliefs-with-glues {len(n)}, most crack levels in one column {mx}, histogram {dict(sorted(tot.items()))}',flush=True)
    if ex: print('   example', ex)
    if time.time()-t0>TL: print('time'); break
