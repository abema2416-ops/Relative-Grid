# Prism test: for ONE sideways step with fixed (axis, direction, anchor a, factor f) between 3D reliefs,
# how many different result reliefs are there, compared with 2^M (M = columns of the result)?
from g3 import *
box=tuple(int(x) for x in sys.argv[1:4]); D=int(sys.argv[4]); TL=float(sys.argv[5])
one=(frozenset({(0,0,0)}),frozenset()); L=[one]; seen={one}; t0=time.time()
for d in range(D-1):
    n=[]
    for s in L:
        for k,v in succ(s,box).items():
            for o in v:
                if o not in seen: seen.add(o); n.append(o)
    L=n
print('states',len(seen),round(time.time()-t0),'s',flush=True)
worst=collections.defaultdict(float); ex={}; pushes=viol=0; nst=0
for s in sorted(seen,key=lambda s:-len(s[0])):
    if time.time()-t0>TL: break
    c,g=s; nst+=1
    for ax in (0,1):
        for sg in (1,-1):
            for a in sorted({sg*p[ax] for p in c}):
                op=options(c,g,ax,sg,a); anch=[o for t,o in op if t]; rest=[o for t,o in op if not t]
                if not anch or len(anch)+len(rest)>20: continue
                res=collections.defaultdict(set)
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
                            res[f].add(r)
                            # prism check: a moved cell pushes every cell right in front of it in its line
                            for p in G:
                                q=list(p); q[ax]+=sg; q=tuple(q)
                                if q in c:
                                    pushes+=1; viol+= q not in G
                for f,R in res.items():
                    Mr=max(len(r)*len(r[0]) for r in R); b=math.log2(len(R))/Mr
                    if b>worst[Mr]: worst[Mr]=b; ex[Mr]=(relief(c),ax,sg,a,f,len(R))
print('states tested',nst,'prism: cells pushed',pushes,'not moved with the pusher',viol)
print('max log2(results)/M for fixed axis, direction, anchor, factor:')
for M in sorted(worst): print(' M',M,round(worst[M],3),ex[M])
