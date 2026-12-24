# The constant for l_rel is 1: checks of the construction.
# Gadget = list of anchors a_1..a_k (f=4); a column uses some of them, each use is h -> 4h-3a.
import random, math, sys, itertools
import numpy as np
sys.path.insert(0,'/home/claude/np/py')
def main_block(m,rng,k=None):
    P=4**m; A=[int(x) for x in rng.integers(1,P+1,k or 2*m)]
    # W[j] = residue mod 4^j-progressions reached by exactly j uses, with a word that does it
    S=[{0:()}]+[{} for _ in range(m)]
    for i,a in enumerate(A):
        for j in range(m,0,-1):
            for r,w in S[j-1].items(): S[j].setdefault((4*r-3*a)%P,w+(i,))
    return A,P,S[m]
def gadget(m,rng,tries=30):
    A,P,good=main_block(m,rng); dens=[len(good)/P]; words=dict(good); A=list(A)
    while len(words)<P:
        best=None
        for _ in range(tries):                       # level: 2 anchors for every class mod 4
            B=[int(4*rng.integers(0,P)+c)+(4 if c==0 else 0) for c in range(4) for _ in (0,1)]
            nw={}
            for q,b in enumerate(B):
                for r in range(b%4,4*P,4):
                    x=(r+3*b)//4%P
                    if x in words: nw.setdefault(r,words[x]+(len(A)+q,))
            if best is None or len(nw)>len(best[1]): best=(B,nw)
        A+=best[0]; words=best[1]; P*=4; dens.append(len(words)/P)
    return A,P,words,dens
def back(t,G,levels):
    A,P,words=G; amax=max(A); out=[]
    for _ in range(levels):
        if t>P*amax:
            w=words[t%P]; x=t
            for i in reversed(w): assert (x+3*A[i])%4==0; x=(x+3*A[i])//4; assert x>A[i]
            out.append(w); t=x
        else: out.append(())
    return t,out[::-1]
def ternary(ts):                                      # theorem 26(b): returns steps [(a,f,set of columns)]
    ts=list(ts); st=[]
    while max(ts)>3:
        for a in (1,2,3):
            g={i for i,t in enumerate(ts) if t>a and (t-a)%3==0}
            for i in g: ts[i]=a+(ts[i]-a)//3
            st.append((a,3,g))
    st.append((1,2,{i for i,t in enumerate(ts) if t==3})); ts=[2 if t==3 else t for t in ts]
    even={i for i,t in enumerate(ts) if t==2 and i%2==0}; odd={i for i,t in enumerate(ts) if t==2 and i%2}
    return [(0,2,even),(0,2,odd)]+st[::-1]
def plan(ts,G,levels):
    b=[back(t,G,levels) for t in ts]; st=ternary([x for x,_ in b])
    for L in range(levels):
        for i,a in enumerate(G[0]): st.append((a,4,{c for c,(x,w) in enumerate(b) if i in w[L]}))
    return [s for s in st if s[2]]
if __name__=='__main__':
    rng=np.random.default_rng(3)
    for m in (3,4):
        A,P,words,dens=gadget(m,rng); assert set(words)==set(range(P))
        print(f'm={m}: covered share by levels {[round(d,4) for d in dens]}; steps {len(A)}, multiplier 4^{round(math.log(P,4))}, ratio {len(A)/math.log2(P):.3f}',flush=True)
    # independent replay on cells with the faithful model: narrow relief, tall columns, small gadget f=4 (8 anchors, all residues mod 16)
    from grid import do_stretch, heights
    for s in range(10**6):
        r2=np.random.default_rng(s); A,P,w=main_block(2,r2,8)
        if len(w)==P: break
    assert len(w)==P; G=(A,P,w); print('small gadget',A,'residues mod',P,'all covered')
    r=random.Random(5)
    for trial in range(6):
        ts=[r.randint(1,1200) for _ in range(9)]; lv=1
        st=plan(ts,G,lv); cells={(0,0)}; gl=set(); cells,gl=do_stretch(cells,gl,{(0,0)},0,1,len(ts)); n=1
        for a,f,g in st:
            H={}
            for x,y in cells: H[x]=max(H.get(x,0),y+1)
            grp={(x,y) for x,y in cells if x in g and y>=a}; assert all(H[x]>a for x in g)
            o=do_stretch(cells,gl,grp,1,1,f); assert o is not None; cells,gl=o; n+=1
        assert heights(cells)==ts; print('cells: target',ts,'built in',n,'steps, gadget used by',sum(1 for t in ts if t>P*max(A)),'columns')
