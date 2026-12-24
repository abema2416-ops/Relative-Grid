# Поиск: плоский сплошной рельеф с > 2^(l-1) разными высотами за l растяжений,
# если по дороге разрешены любые фигуры (висящие куски, пустоты).
# Модель: grid.py (точный перенос doStretch из репозитория).
import random, sys, time
from grid import do_stretch, pieces, heights
BOX = int(sys.argv[2]) if len(sys.argv)>2 else 40
def bbox(c):
    xs=[p[0] for p in c]; ys=[p[1] for p in c]
    return max(xs)-min(xs)+1, max(ys)-min(ys)+1
def rand_move(cells, glues, rnd):
    ax=rnd.randint(0,1); sg=rnd.choice((1,-1))
    ps=pieces(cells,glues,ax,sg)
    pos=sorted({sg*(p[1] if ax else p[0]) for p in cells})
    a=rnd.choice(pos)
    opts=[]; anch=[]
    for ln,cs,u,v in ps:
        if u<=a<=v: anch.append(frozenset(c for c in cs if sg*(c[1] if ax else c[0])>=a))
        elif u>a: opts.append(frozenset(cs))
    if not anch: return None
    pr=rnd.random()
    G=set()
    k=[x for x in anch if rnd.random()<pr] or [rnd.choice(anch)]
    for x in k: G|=x
    q=rnd.random()
    for x in opts:
        if rnd.random()<q: G|=x
    f=rnd.choice((2,2,2,3,3,4,5))
    r=do_stretch(cells,glues,G,ax,sg,f)
    if r is None: return None
    w,h=bbox(r[0])
    if w>BOX or h>BOX: return None
    return (frozenset(r[0]),frozenset(r[1]))
def nheights(cells):
    h=heights(cells)
    return None if h is None else len(set(h))
def run(L, secs, seed):
    rnd=random.Random(seed); best=0; t0=time.time(); tries=0
    while time.time()-t0<secs:
        s=(frozenset({(0,0)}),frozenset()); path=[]
        ok=True
        for i in range(L):
            for _ in range(30):
                r=rand_move(s[0],s[1],rnd)
                if r: break
            if not r: ok=False; break
            s=r; path.append(s)
        tries+=1
        if not ok: continue
        n=nheights(s[0])
        if n and n>best:
            best=n; print('l=',L,'высот',n,'предел',2**(L-1),'клеток',len(s[0]),flush=True)
            if n>2**(L-1):
                print('НАРУШЕНИЕ', sorted(s[0])); return
    print('l=',L,'попыток',tries,'лучшее',best)
L=int(sys.argv[1]); run(L, float(sys.argv[3]) if len(sys.argv)>3 else 60, int(sys.argv[4]) if len(sys.argv)>4 else 1)
