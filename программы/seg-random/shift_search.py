# Targeted search for counterexamples to the segment rule at l_alpha = 4 (and 5):
# random chains whose steps take tails of runs / whole runs (incl. runs that get shifted).
import random, sys
exec(open('rnd.py').read().split("random.seed")[0])
def runs(cells, ax):
    lines={}
    for c in cells:
        key=c[:ax]+c[ax+1:]; lines.setdefault(key,[]).append(c[ax])
    out=[]
    for key,v in lines.items():
        v.sort(); cur=[v[0]]
        for q in v[1:]:
            if q==cur[-1]+1: cur.append(q)
            else: out.append((key,cur)); cur=[q]
        out.append((key,cur))
    return out
def cell(key,ax,q): return key[:ax]+(q,)+key[ax:]
def rand_step(cells,glue,dim):
    ax=random.randrange(dim); s=random.choice((1,-1)); f=random.choice((2,2,3))
    G=set()
    for key,v in runs(cells,ax):
        r=random.random()
        if r<0.45: continue
        vv=v if s==1 else v[::-1]
        if r<0.75: G|={cell(key,ax,q) for q in vv}
        else:
            p=random.randrange(len(vv)); G|={cell(key,ax,q) for q in vv[p:]}
    if not G: return None
    return stretch(cells,glue,frozenset(G),ax,s,f), (ax,s,f)
seed,dim,L,N,maxcells=map(int,sys.argv[1:6]); random.seed(seed)
tested=0;found=0
for it in range(N):
    cells=frozenset({(0,)*dim}); glue=frozenset(); ok=True; chain=[]
    for step in range(L):
        for tries in range(200):
            r=rand_step(cells,glue,dim)
            if r and r[0] and len(r[0][0])<=maxcells and r[0][0]!=cells:
                (cells,glue),info=r; chain.append(info); break
        else: ok=False;break
    if not ok: continue
    tested+=1
    d=lseg(cells,dim,L,4)
    print("ok" if d is not None else "NONE", len(cells), d, flush=True)
    if d is None:
        found+=1; print("CANDIDATE",sorted(norm(cells)),chain,flush=True)
print("tested",tested,"candidates",found,flush=True)
