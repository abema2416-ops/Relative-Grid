import sys
sys.path.insert(0,'/home/claude/relative-grid/программы/seg-random')
src=open('/home/claude/relative-grid/программы/seg-random/rnd.py').read().split("random.seed")[0]
exec(src)
def pieces(cells,glue,ax,glued):
    lines={}
    for c in cells:
        key=c[:ax]+c[ax+1:]; lines.setdefault(key,[]).append(c[ax])
    out=[]
    def cell(key,q): return key[:ax]+(q,)+key[ax:]
    for key,v in lines.items():
        v.sort(); cur=[v[0]]
        for q in v[1:]:
            link = q==cur[-1]+1 and (not glued or frozenset((cell(key,cur[-1]),cell(key,q))) in glue)
            if link: cur.append(q)
            else: out.append((key,cur)); cur=[q]
        out.append((key,cur))
    return out
def steps(cells,glue,dim,fmax,glued):
    out=[]
    for ax in range(dim):
        segs=pieces(cells,glue,ax,glued)
        def cell(key,q): return key[:ax]+(q,)+key[ax:]
        for s in (1,-1):
            for kind in (0,1):
                groups={}
                for key,v in segs:
                    k=(v[0] if s==1 else v[-1]) if kind==0 else (v[-1] if s==1 else v[0])
                    groups.setdefault(k,[]).append((key,v))
                for k,g in groups.items():
                    for m in range(1,1<<len(g)):
                        G=set()
                        for b in range(len(g)):
                            if m>>b&1:
                                key,v=g[b]
                                if kind==0: G|={cell(key,q) for q in v}
                                else: G.add(cell(key, v[-1] if s==1 else v[0]))
                        for f in range(2,fmax+1):
                            r=stretch(cells,glue,frozenset(G),ax,s,f)
                            if r: out.append(r)
    return out
def run(W,H,D,glued):
    best={}
    start=(frozenset({(0,0)}),frozenset()); seen={start}; fr=[start]; best[norm(start[0])]=0
    for d in range(1,D+1):
        nf=[]
        for c,g in fr:
            for nc,ng in steps(c,g,2,max(W,H),glued):
                n=norm(nc)
                if max(x for x,y in n)>=W or max(y for x,y in n)>=H: continue
                m=[min(x for x,y in nc),min(y for x,y in nc)]
                sh=lambda p:(p[0]-m[0],p[1]-m[1])
                key=(n,frozenset(frozenset(map(sh,e)) for e in ng))
                if key in seen: continue
                seen.add(key); nf.append((nc,ng))
                if n not in best: best[n]=d
        fr=nf
    return best
W,H,D,afile=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
A={}
for line in open(afile):
    a=line.split(); A[frozenset(tuple(map(int,x.split(','))) for x in a[1:])]=int(a[0])
for glued in (False,True):
    B=run(W,H,D,glued)
    eq=sum(1 for k,v in A.items() if B.get(k)==v)
    worse=[(sorted(k),v,B.get(k)) for k,v in A.items() if B.get(k)!=v]
    print("glued-pieces" if glued else "cell-runs", "shapes",len(A),"equal",eq,"different",len(worse))
    for w in worse[:3]: print("  ",w)
