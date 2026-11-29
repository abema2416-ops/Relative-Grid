import sys
src=open('/home/claude/relative-grid/программы/seg-random/rnd.py').read().split("random.seed")[0]
exec(src)
exec(open('segcmp.py').read().split("W,H,D,afile")[0].split("exec(src)")[1])
def run_chain(chain):
    cells=frozenset({(0,0)}); glue=frozenset()
    for G,ax,s,f in chain:
        r=stretch(cells,glue,frozenset(G),ax,s,f)
        assert r, ("inadmissible",G,ax,s,f)
        cells,glue=r
    return cells,glue
def lseg_exact(target,maxd,glued):
    t=norm(target); W=max(x for x,y in t)+1; H=max(y for x,y in t)+1
    start=(frozenset({(0,0)}),frozenset()); seen={start}; fr=[start]
    for d in range(1,maxd+1):
        nf=[]
        for c,g in fr:
            for nc,ng in steps(c,g,2,max(W,H),glued):
                n=norm(nc)
                if n==t: return d
                if max(x for x,y in n)>=W or max(y for x,y in n)>=H: continue
                m=[min(x for x,y in nc),min(y for x,y in nc)]
                sh=lambda p:(p[0]-m[0],p[1]-m[1])
                key=(n,frozenset(frozenset(map(sh,e)) for e in ng))
                if key in seen: continue
                seen.add(key); nf.append((nc,ng))
        fr=nf
    return None
# chain for first counterexample (coordinates as printed, each in the normalized frame of the previous shape)
def normst(cells,glue):
    m=[min(x for x,y in cells),min(y for x,y in cells)]
    sh=lambda p:(p[0]-m[0],p[1]-m[1])
    return frozenset(map(sh,cells)), frozenset(frozenset(map(sh,e)) for e in glue)
cells=frozenset({(0,0)}); glue=frozenset()
for G,ax,s,f in [([(0,0)],1,-1,3),([(0,1)],0,1,2),([(1,1)],1,-1,3),([(0,1),(0,2),(0,3),(1,0),(1,2)],0,-1,2)]:
    r=stretch(cells,glue,frozenset(G),ax,s,f); assert r,(G,ax,s,f); cells,glue=normst(*r)
    print(sorted(cells))
target=cells
for y in range(3,-1,-1): print(''.join('#' if (x,y) in target else '.' for x in range(4)))
print("l_seg (cell runs) <=5:", lseg_exact(target,5,False))
print("l_seg (glued pieces) <=5:", lseg_exact(target,5,True))
