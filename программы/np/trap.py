# Fixed target, separate bodies, rule P3. Box W x H (plane). A move stretches ONE body: axis, direction, floor a, factor f;
# the body's cells beyond the floor move outward (x -> a+f(x-a) .. +f-1), cells below stay. Bodies are solid (no cracks).
# "Shared trap": after a first move, every body on its own can still reach its part of the target,
# but together they cannot (they block each other) -- the cost comes from the interaction, not from one body.
import random, sys
W,H=7,4
def moves(state):
    occ={c for b in state for c in b}
    for i,b in enumerate(state):
        others=occ-b
        for ax in (0,1):
            for d in (1,-1):
                for a in range(-1, (W if ax==0 else H)+1):
                    for f in (2,3):
                        nb=set(); moved=False; ok=True
                        for c in b:
                            x=c[ax]
                            if (x-a)*d>0 or (d==1 and x>=a and a>=0 and x-a>=0 and False):
                                pass
                            if d==1: beyond = x>=a
                            else:    beyond = x<=a
                            if not beyond: nb.add(c); continue
                            moved=True
                            for j in range(f):
                                q = a+f*(x-a)+j if d==1 else a-(f*(a-x)+j)
                                cc=(q,c[1]) if ax==0 else (c[0],q)
                                if not(0<=cc[0]<W and 0<=cc[1]<H) or cc in others: ok=False;break
                                nb.add(cc)
                            if not ok: break
                        if ok and moved and nb!=b:
                            yield i, tuple(frozenset(nb) if k==i else s for k,s in enumerate(state))
def reach(state,target,dmax):
    fr={state}; seen={state}
    for d in range(dmax+1):
        if target in fr: return d
        if d==dmax: break
        nf=set()
        for s in fr:
            for _,t in moves(s):
                if t not in seen and all(t[k]<=target[k] or True for k in range(len(t))):
                    seen.add(t); nf.add(t)
        fr=nf
        if len(seen)>200000: return None
    return None
def main():
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    inst=0; traps=0; ex=None
    for _ in range(400):
        # 2 bodies, single cells at random spots; target = state after 3 random moves
        cells=random.sample([(x,y) for x in range(W) for y in range(H)],2)
        S=tuple(frozenset([c]) for c in cells); T=S
        for _ in range(3):
            opts=list(moves(T)); 
            if not opts: break
            T=random.choice(opts)[1]
        if T==S: continue
        L=reach(S,T,4)
        if L is None: continue
        inst+=1
        for i,X in moves(S):
            joint=reach(X,T,4)
            if joint is not None: continue
            alone=all(reach((X[k],),(T[k],),4) is not None for k in range(2))
            if alone:
                traps+=1
                if ex is None: ex=(S,T,X,L)
    print('instances',inst,'shared traps (first moves)',traps)
    if ex:
        S,T,X,L=ex; show=lambda st:[sorted(b) for b in st]
        print('start',show(S)); print('target',show(T),'l =',L); print('bad first move ->',show(X))
if __name__=="__main__": main()
