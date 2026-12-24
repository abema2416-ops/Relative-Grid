# Our build problem as one yes/no formula (Mukhammad's idea: per cell and step -- can it go there, did it go, who is next to it now).
# Variable occ[t][b][c]: body b holds cell c after step t. One move per step (or none). The next picture depends only on the current one.
# Cross-check with brute-force search (trap.py) on random tasks.
import random, sys, itertools
from pysat.solvers import Cadical153
from trap import moves, reach, W, H
CELLS=[(x,y) for x in range(W) for y in range(H)]
def movelist(nb):
    M=[]
    for b in range(nb):
        for ax in (0,1):
            for d in (1,-1):
                for a in range(-1,(W if ax==0 else H)+1):
                    for f in (2,3): M.append((b,ax,d,a,f))
    return M
def image(c,ax,d,a,f):
    x=c[ax]; beyond = x>=a if d==1 else x<=a
    if not beyond: return False,[c]
    out=[]
    for j in range(f):
        q=a+f*(x-a)+j if d==1 else a-(f*(a-x)+j)
        out.append((q,c[1]) if ax==0 else (c[0],q))
    return True,out
def solve(S,T,tmax):
    nb=len(S); M=movelist(nb)
    for steps in range(tmax+1):
        cnt=[0]; new=lambda: (cnt.__setitem__(0,cnt[0]+1) or cnt[0])
        occ=[[{c:new() for c in CELLS} for b in range(nb)] for t in range(steps+1)]
        cl=[]
        for b in range(nb):
            for c in CELLS: cl.append([occ[0][b][c]] if c in S[b] else [-occ[0][b][c]])
            for c in CELLS: cl.append([occ[steps][b][c]] if c in T[b] else [-occ[steps][b][c]])
        for t in range(steps+1):
            for c in CELLS:
                for b1,b2 in itertools.combinations(range(nb),2): cl.append([-occ[t][b1][c],-occ[t][b2][c]])  # rule P3
        for t in range(steps):
            s={k:new() for k in range(len(M))}
            for k1,k2 in itertools.combinations(range(len(M)),2): pass
            ks=list(s.values())
            # at most one move per step (sequential counter would be smaller; pairwise is fine here)
            from pysat.card import CardEnc
            enc=CardEnc.atmost(ks,1,top_id=cnt[0]); cnt[0]=max(cnt[0],enc.nv); cl+=enc.clauses
            sel=[new() for b in range(nb)]
            for b in range(nb):
                mine=[s[k] for k,m in enumerate(M) if m[0]==b]
                cl.append([-sel[b]]+mine); cl+=[[sel[b],-v] for v in mine]
                for c in CELLS:  # body not moved: stays as it is
                    cl.append([sel[b],-occ[t][b][c],occ[t+1][b][c]]); cl.append([sel[b],occ[t][b][c],-occ[t+1][b][c]])
            for k,(b,ax,d,a,f) in enumerate(M):
                v=s[k]; src={c:[] for c in CELLS}; beyond=[]
                for c in CELLS:
                    by,img=image(c,ax,d,a,f)
                    if by: beyond.append(c)
                    if any(not(0<=q[0]<W and 0<=q[1]<H) for q in img): cl.append([-v,-occ[t][b][c]]); continue  # wall
                    for q in img: src[q].append(c)
                cl.append([-v]+[occ[t][b][c] for c in beyond])        # something must move
                for q in CELLS:
                    cl.append([-v,-occ[t+1][b][q]]+[occ[t][b][c] for c in src[q]])
                    for c in src[q]: cl.append([-v,-occ[t][b][c],occ[t+1][b][q]])
        with Cadical153(bootstrap_with=cl) as sv:
            if sv.solve(): return steps
    return None
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 7); agree=0; n=0; dis=[]
for _ in range(40):
    cells=random.sample(CELLS,2); S=tuple(frozenset([c]) for c in cells); T=S
    for _ in range(3):
        o=list(moves(T))
        if not o: break
        T=random.choice(o)[1]
    if T==S: continue
    L=reach(S,T,4)
    if L is None: continue
    Z=solve(S,T,4); n+=1; agree+= (Z==L)
    if Z!=L: dis.append((S,T,L,Z))
print('tasks',n,'formula agrees with search',agree, dis[:2])
