# One body alone in 3D (stretches only, sweep counted). For a chosen start and home: all shortest routes,
# the cells each route sweeps, and the cells that only some routes sweep ("private" cells, where other bodies'
# starts or homes would create a route-dependent "before" arrow).
import itertools, sys
FS=range(2,9)
def moves(b,box):
    X,Y,Z=box
    for ax in range(3):
        for d in (1,-1):
            lo=min(c[ax] for c in b); hi=max(c[ax] for c in b)
            for a in range(lo-4,hi+5):
                for f in FS:
                    nb=set(); sw=set(); moved=False; ok=True
                    for c in b:
                        x=c[ax]; beyond = x>=a if d==1 else x<=a
                        if not beyond: nb.add(c); continue
                        moved=True
                        s0 = a+f*(x-a) if d==1 else a-(f*(a-x)+f-1)
                        land=range(s0,s0+f)
                        for p in range(min(x,s0),max(x,s0+f-1)+1):
                            cc=list(c); cc[ax]=p; cc=tuple(cc)
                            if not all(0<=cc[i]<box[i] for i in range(3)): ok=False;break
                            sw.add(cc)
                        if not ok: break
                        for p in land:
                            cc=list(c); cc[ax]=p; nb.add(tuple(cc))
                    if ok and moved:
                        nb=frozenset(nb)
                        if nb!=b: yield nb, frozenset(sw)
def routes(start,home,box,maxd=3):
    start=frozenset({start}); out=[]
    fr=[(start,[],frozenset())]
    for d in range(1,maxd+1):
        nf=[]
        for b,path,sw in fr:
            for nb,s in moves(b,box):
                if len(nb)>len(home): continue
                if nb==home: out.append((path+[nb],sw|s))
                elif d<maxd: nf.append((nb,path+[nb],sw|s))
        if out: return d,out
        fr=nf
    return None,[]
if __name__=='__main__':
    box=(12,12,12); start=(1,1,1)
    for name,home in (('2 routes (xy / yx)',frozenset((x,y,1) for x in (3,4) for y in (3,4))),
                      ('cube home (x,y,z)',frozenset((x,y,z) for x in (3,4) for y in (3,4) for z in (3,4)))):
        d,rs=routes(start,home,box)
        sws={sw for _,sw in rs}
        print(name,': shortest',d,'moves;',len(rs),'shortest routes;',len(sws),'different swept sets')
        common=frozenset.intersection(*sws)
        for sw in sorted(sws,key=len): print('   private cells:',sorted(sw-common))
