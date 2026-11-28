import sys
def is_comb(O):
    O=set(O)
    if len(O)==1: return True
    for ax in (0,1):
        oth=1-ax
        for c0 in {p[oth] for p in O}:
            spine=sorted(p for p in O if p[oth]==c0)
            xs=[p[ax] for p in spine]
            if xs!=list(range(min(xs),max(xs)+1)): continue
            rest=O-set(spine)
            if not rest:
                return True
            for s in (1,-1):
                # teeth: for each spine cell, cells c0+s*k
                teeth={}
                okk=True
                for p in rest:
                    k=s*(p[oth]-c0)
                    if k<=0: okk=False;break
                    q=list(p);q[oth]=c0
                    if tuple(q) not in O: okk=False;break
                if not okk: continue
                lens=set()
                for p in spine:
                    k=0
                    while True:
                        q=list(p);q[oth]=c0+s*(k+1)
                        if tuple(q) in O: k+=1
                        else: break
                    if k: lens.add(k)
                # all teeth same length and contiguous, and rest exactly teeth
                if len(lens)==1:
                    g=lens.pop(); cnt=sum(1 for p in spine for k in range(1,g+1) if (lambda q:(tuple(q) in O))([p[0] if ax==0 else p[0]+0, 0]) or True)
                    T=set()
                    for p in spine:
                        q=list(p);q[oth]=c0+s
                        if tuple(q) in O:
                            for k in range(1,g+1):
                                r=list(p);r[oth]=c0+s*k;T.add(tuple(r))
                    if T==rest: return True
    return False
bad=0;stat={}
for line in open(sys.argv[1]):
    a=line.split();d=int(a[0]);O=[tuple(map(int,x.split(','))) for x in a[1:]]
    c=is_comb(O)
    stat[(d<=2,c)]=stat.get((d<=2,c),0)+1
print(stat)
