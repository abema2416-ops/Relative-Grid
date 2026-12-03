# (1) Author's count: S* = S plus every side contact inside one piece; tunnels t = b1, cavities p = b2 of K(O,S*).
# (2) Cut count (as in the plane theorem): b1, b2 of K(O,S). Check whether admissible stretches keep it (3D analog of thm:holes(b)).
import itertools, random, sys
from partial import betti, local_chi, neighbours, UF
def pieces(O,S):
    uf=UF()
    for c in O: uf.f(c)
    for a,b in S: uf.u(a,b)
    return uf
def star(O,S):
    uf=pieces(O,S); return [p for p in neighbours(O) if uf.f(p[0])==uf.f(p[1])]
def counts(O,S):
    b0,b1,b2,b3,chi=betti(O,S); return b1,b2
def author(O,S):
    S2=star(O,S); b0,b1,b2,b3,chi=betti(O,S2)
    npieces=len({pieces(O,S).f(c) for c in O})
    assert b1==npieces+b2-local_chi(O,S2)
    return b1,b2
def stretch(O,S,G,ax,s,f):
    Oset=set(O); G=set(G)
    pos=lambda c: s*c[ax]
    a=min(pos(c) for c in G)
    def img(c,j):
        q=list(c); q[ax]=s*(a+f*(pos(c)-a)+j); return tuple(q)
    new=[c for c in O if c not in G]; rest=set(new)
    for c in G:
        for j in range(f):
            q=img(c,j)
            if q in rest: return None
    S2=[]
    for c in G:
        for j in range(1,f): S2.append((img(c,j-1),img(c,j)))
    for (c,d) in S:
        cg,dg=c in G,d in G
        along = c[ax]!=d[ax]
        if not cg and not dg: S2.append((c,d)); continue
        if cg and dg:
            if along:
                lo,hi=(c,d) if pos(c)<pos(d) else (d,c)
                S2.append((img(lo,f-1),img(hi,0)))
            else:
                for j in range(f): S2.append((img(c,j),img(d,j)))
            continue
        g,o=(c,d) if cg else (d,c)
        if along:
            if pos(o)==pos(g)-1 and pos(g)==a: S2.append((o,img(g,0)))
            else: return None
        else:
            if pos(g)==a: S2.append((o,img(g,0)))
            else: return None
    O2=new+[img(c,j) for c in G for j in range(f)]
    return O2,S2
if __name__=='__main__':
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 7)
    tests=chg_cut=chg_auth=0; ex=None
    for it in range(int(sys.argv[2]) if len(sys.argv)>2 else 4000):
        dims=(random.choice([2,3,4]),random.choice([2,3]),random.choice([1,2,3]))
        O=[c for c in itertools.product(*map(range,dims)) if random.random()<random.choice([0.6,0.8,1.0])]
        if len(O)<2: continue
        S=[p for p in neighbours(O) if random.random()<random.choice([0.5,0.8,0.95,1.0])]
        for _ in range(6):
            ax=random.randrange(3); s=random.choice([1,-1]); f=random.choice([2,2,3])
            G=[c for c in O if random.random()<0.5]
            if not G: continue
            r=stretch(O,S,G,ax,s,f)
            if r is None: continue
            O2,S2=r; tests+=1
            if counts(O,S)!=counts(O2,S2): chg_cut+=1
            if author(O,S)!=author(O2,S2):
                chg_auth+=1
                if ex is None or len(O)<len(ex[0]): ex=(O,S,O2,S2)
    print('admissible stretches tested',tests,'| cut count changed',chg_cut,'| author count changed',chg_auth)
    if ex:
        O,S,O2,S2=ex; print('smallest example where the author count changes:',sorted(O),'->',author(O,S),author(O2,S2))
    # comparison table
    def ring(): return [(x,y,0) for x in range(3) for y in range(3) if (x,y)!=(1,1)]
    R=ring(); C=(1,1,0); full=R+[C]
    rows=[('кольцо 3x3x1, всё склеено',R,neighbours(R)),
          ('кольцо + несклеенная пробка',full,neighbours(R)),
          ('пробка склеена с одной стороны',full,neighbours(R)+[(C,(1,2,0))]),
          ('пробка склеена со всех сторон',full,neighbours(full)),
          ('кольцо с одним несклеенным стыком',R,[p for p in neighbours(R) if p!=((0,0,0),(1,0,0))])]
    cube=list(itertools.product(range(3),repeat=3))
    rows+=[('куб 3x3x3, центр ни с чем не склеен',cube,[p for p in neighbours(cube) if (1,1,1) not in p]),
           ('куб 3x3x3, одна внутренняя трещина',cube,[p for p in neighbours(cube) if p!=((1,1,1),(1,1,2))])]
    two=[(x,y,0) for x in range(2) for y in range(3)]
    rows+=[('квадрат 2x3, средний стык не склеен',two,[p for p in neighbours(two) if p!=((0,1,0),(1,1,0))])]
    for name,O,S in rows: print(f'{name:40s} разрезы b1,b2={counts(O,S)}  автор t,p={author(O,S)}')
