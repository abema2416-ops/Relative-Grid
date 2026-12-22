# Lemma check. Q(state) = heights of a relief + levels of vertical cracks (touching, unglued cells in one column).
# For EVERY admissible stretch relief -> relief: Q' is inside Q+U(Q), or D(Q), or Q+{one new k < max height}.
import sys, itertools, time
sys.path.insert(0,'/home/claude/np/py')
from grid import do_stretch, heights
def norm(s):
    mx=min(p[0] for p in s[0]); my=min(p[1] for p in s[0]); t=lambda p:(p[0]-mx,p[1]-my)
    return frozenset(map(t,s[0])),frozenset(tuple(sorted((t(a),t(b)))) for a,b in s[1])
def Q(s):
    q=set(heights(s[0]))
    for x,y in s[0]:
        if (x,y+1) in s[0] and ((x,y),(x,y+1)) not in s[1]: q.add(y+1)
    return q
W,H,D,TL=[int(a) for a in sys.argv[1:5]]
st=norm(({(0,0)},set())); layer=[st]; seen={st}; steps=bad=cr=0; t0=time.time(); maxQ={0:1}
for d in range(1,D+1):
    nxt=[]
    for s in layer:
        if time.time()-t0>TL: break
        cells=sorted(s[0]); q=Q(s); M=max(q|set(heights(s[0])))
        for r in range(1,len(cells)+1):
            for G in itertools.combinations(cells,r):          # every subset of cells, no lemma used
                for ax,sg in ((0,1),(0,-1),(1,1),(1,-1)):
                    for f in range(2,(H if ax else W)+1):
                        o=do_stretch(s[0],s[1],G,ax,sg,f)
                        if o is None: break
                        o=norm(o)
                        if max(p[0] for p in o[0])>=W or max(p[1] for p in o[0])>=H: break
                        if heights(o[0]) is None: continue
                        steps+=1; q2=Q(o); cr+=len(q2)>len(set(heights(o[0])))
                        if ax==0: ok=len(q2-q)<=1 and all(k<max(heights(s[0])) for k in q2-q)
                        elif sg==1:
                            a=min(p[1] for p in G); ok=q2<=q|{a+f*(h-a) for h in q if h>a}
                        else:
                            m=max(p[1] for p in G)+1; ok=q2<={f*min(h,m)+max(h-m,0) for h in q}
                        if not ok:
                            bad+=1
                            if bad<4: print('НАРУШЕНИЕ',heights(s[0]),q,'->',heights(o[0]),q2,ax,sg,f,G)
                        if o not in seen: seen.add(o); nxt.append(o)
    else:
        maxQ[d]=max((len(Q(o)) for o in nxt),default=0); layer=nxt; print(f'глубина {d}: новых состояний {len(nxt)}, max|Q|={maxQ[d]}, предел {2**(d-1)}',flush=True); continue
    print('время вышло на глубине',d); break
print(f'коробка {W}x{H}: шагов рельеф->рельеф {steps}, с трещинами {cr}, нарушений {bad}')
