# Holes of a 3D object with partial gluing. Complex K(O,S): a cube per cell; the common side of a glued pair is one face,
# a crack (touching, not glued) keeps two separate faces. Betti numbers over GF(2) from the boundary maps, against the
# local formula chi = |O| - |S| + B - r: B = sum over lattice points of the cycle rank of the glue graph around the point,
# r = number of unit edges surrounded by four cubes glued in a ring. Then holes d = b0 + b2 - chi.
import itertools, random, sys
def rank2(rows):
    rows=[r for r in rows if r]; rank=0; piv={}
    for r in rows:
        while r:
            h=r.bit_length()-1
            if h in piv: r^=piv[h]
            else: piv[h]=r; rank+=1; break
    return rank
class UF:
    def __init__(s): s.p={}
    def f(s,x):
        s.p.setdefault(x,x)
        while s.p[x]!=x: s.p[x]=s.p[s.p[x]]; x=s.p[x]
        return x
    def u(s,a,b): s.p[s.f(a)]=s.f(b)
def cube_faces(c):   # face = (axis, side) -> its 4 corner points; edges as point pairs
    x,y,z=c; out=[]
    for ax in range(3):
        for sd in (0,1):
            pts=[]
            for a in (0,1):
                for b in (0,1):
                    p=[x,y,z]; p[ax]+=sd; o=[i for i in range(3) if i!=ax]; p[o[0]]+=a; p[o[1]]+=b; pts.append(tuple(p))
            out.append(((ax,sd),pts))
    return out
def edges_of(pts):  # the 4 edges of a face given its 4 corners in order (00,01,10,11)
    a,b,c,d=pts; return [(a,b),(a,c),(b,d),(c,d)]
def betti(O,S):
    O=list(O); idx={c:i for i,c in enumerate(O)}
    fuf,euf,vuf=UF(),UF(),UF()
    for c in O:
        for (k,pts) in cube_faces(c):
            fuf.f((c,k))
            for e in edges_of(pts): euf.f((c,tuple(sorted(e))))
            for p in pts: vuf.f((c,p))
    for (a,b) in S:   # glued pair: identify the common face, its edges and corners
        ax=[i for i in range(3) if a[i]!=b[i]][0]; lo,hi=(a,b) if a[ax]<b[ax] else (b,a)
        fl=[pts for (k,pts) in cube_faces(lo) if k==(ax,1)][0]
        fuf.u((lo,(ax,1)),(hi,(ax,0)))
        for e in edges_of(fl): euf.u((lo,tuple(sorted(e))),(hi,tuple(sorted(e))))
        for p in fl: vuf.u((lo,p),(hi,p))
    F={fuf.f(x) for x in list(fuf.p)}; E={euf.f(x) for x in list(euf.p)}; V={vuf.f(x) for x in list(vuf.p)}
    Fi={f:i for i,f in enumerate(F)}; Ei={e:i for i,e in enumerate(E)}; Vi={v:i for i,v in enumerate(V)}
    d3=[]; 
    for c in O:
        r=0
        for (k,pts) in cube_faces(c): r^=1<<Fi[fuf.f((c,k))]
        d3.append(r)
    d2=[]; seen=set()
    for c in O:
        for (k,pts) in cube_faces(c):
            f=fuf.f((c,k))
            if f in seen: continue
            seen.add(f); r=0
            for e in edges_of(pts): r^=1<<Ei[euf.f((c,tuple(sorted(e))))]
            d2.append(r)
    d1=[]; seen=set()
    for c in O:
        for (k,pts) in cube_faces(c):
            for e in edges_of(pts):
                ec=euf.f((c,tuple(sorted(e))))
                if ec in seen: continue
                seen.add(ec); d1.append((1<<Vi[vuf.f((c,e[0]))])^(1<<Vi[vuf.f((c,e[1]))]))
    r1,r2,r3=rank2(d1),rank2(d2),rank2(d3)
    b0=len(V)-r1; b1=len(E)-r1-r2; b2=len(F)-r2-r3; b3=len(O)-r3
    return b0,b1,b2,b3,len(V)-len(E)+len(F)-len(O)
def local_chi(O,S):
    Oset=set(O); Sset={frozenset(p) for p in S}
    B=0
    pts={tuple(c[i]+d[i] for i in range(3)) for c in O for d in itertools.product((0,1),repeat=3)}
    for p in pts:
        cubes=[tuple(p[i]-d[i] for i in range(3)) for d in itertools.product((0,1),repeat=3)]
        cubes=[c for c in cubes if c in Oset]; k=len(cubes)
        uf=UF(); s=0
        for a,b in itertools.combinations(cubes,2):
            if sum(abs(a[i]-b[i]) for i in range(3))==1 and frozenset((a,b)) in Sset: s+=1; uf.u(a,b)
        comps=len({uf.f(c) for c in cubes}); B+=s-k+comps
    r=0
    for c in O:
        for ax in range(3):   # unit edges along ax with c as the "low" cube in the other two coordinates
            o=[i for i in range(3) if i!=ax]
            ring=[]
            for a,b in ((0,0),(1,0),(1,1),(0,1)):
                q=list(c); q[o[0]]+=a; q[o[1]]+=b; ring.append(tuple(q))
            if all(q in Oset for q in ring) and all(frozenset((ring[i],ring[(i+1)%4])) in Sset for i in range(4)): r+=1
    return len(O)-len(S)+B-r
def neighbours(O):
    Oset=set(O); out=[]
    for c in O:
        for ax in range(3):
            q=list(c); q[ax]+=1; q=tuple(q)
            if q in Oset: out.append((c,q))
    return out
if __name__=='__main__':
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); N=int(sys.argv[2]) if len(sys.argv)>2 else 2000
    bad=0; b3s=0
    for it in range(N):
        n=random.choice([2,3,3,4]); m=random.choice([2,3]); h=random.choice([1,2,3])
        O=[c for c in itertools.product(range(n),range(m),range(h)) if random.random()<random.choice([0.5,0.7,0.9,1.0])]
        if not O: continue
        S=[p for p in neighbours(O) if random.random()<random.choice([0.3,0.6,0.9,1.0])]
        b0,b1,b2,b3,chi=betti(O,S); lc=local_chi(O,S)
        if lc!=chi or b0-b1+b2-b3!=chi: bad+=1
        b3s+=b3
    print('random objects',N,'local formula wrong',bad,'b3 nonzero',b3s)
    # examples
    ring=[(x,y,0) for x in range(3) for y in range(3) if (x,y)!=(1,1)]
    def all_glued(O): return neighbours(O)
    print('ring 3x3x1 all glued      b0,b1,b2:',betti(ring,all_glued(ring))[:3])
    full=ring+[(1,1,0)]
    print('plug, loose (all cracks)  :',betti(full,all_glued(ring))[:3])
    S=all_glued(ring)+[((1,1,0),(1,2,0))]
    print('plug glued on one side    :',betti(full,S)[:3])
    S=all_glued(full)
    print('plug glued all around     :',betti(full,S)[:3])
    cube=list(itertools.product(range(3),repeat=3)); S=[p for p in all_glued(cube) if (1,1,1) not in p]
    print('3x3x3, centre loose       :',betti(cube,S)[:3])
    S=[p for p in all_glued(cube) if p!=((1,1,1),(1,1,2))]
    print('3x3x3, one inner crack    :',betti(cube,S)[:3])
