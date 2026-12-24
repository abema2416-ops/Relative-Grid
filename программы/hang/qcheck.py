# Проверка леммы о границах Q_v для ЛЮБЫХ плоских фигур (с висящими кусками):
#  вертикальный шаг:   Q' ⊆ Q ∪ φ(Q)   (φ(y)=a+f(y-a) для сдвинутых концов);
#  горизонтальный шаг: Q' ⊆ Q ∪ N,  N — уровни «переломов» в закреплённом столбике.
# Q_v(F) — уровни y, где в каком-то столбике есть конец вертикального куска
# (одна из клеток (x,y-1),(x,y) есть, другой нет, или обе есть, но не склеены).
import random, sys
from grid import do_stretch, pieces, heights
def Qv(cells, glues):
    Q=set()
    for (x,y) in cells:
        for (yy,zz) in ((y,y+1),(y-1,y)):
            A=(x,yy); B=(x,zz)
            if (A in cells)!=(B in cells): Q.add(zz)
            elif A in cells and tuple(sorted((A,B))) not in glues: Q.add(zz)
    return Q
def move(cells,glues,rnd):
    ax=rnd.randint(0,1); sg=rnd.choice((1,-1))
    ps=pieces(cells,glues,ax,sg)
    pos=sorted({sg*(p[1] if ax else p[0]) for p in cells}); a=rnd.choice(pos)
    anch=[];opts=[]
    for ln,cs,u,v in ps:
        if u<=a<=v: anch.append(frozenset(c for c in cs if sg*(c[1] if ax else c[0])>=a))
        elif u>a: opts.append(frozenset(cs))
    if not anch: return None
    G=set(); pr=rnd.random()
    for x in anch:
        if rnd.random()<pr: G|=x
    if not G: G|=rnd.choice(anch)
    q=rnd.random()
    for x in opts:
        if rnd.random()<q: G|=x
    f=rnd.choice((2,3,4)); r=do_stretch(cells,glues,G,ax,sg,f)
    if r is None: return None
    return ax,sg,a,f,G,r
rnd=random.Random(int(sys.argv[1]) if len(sys.argv)>1 else 7)
steps=0; bad=0; rich=0; richrel=0; maxratio=0
for chain in range(int(sys.argv[2]) if len(sys.argv)>2 else 3000):
    c,g=frozenset({(0,0)}),frozenset(); qhist=[]
    for i in range(6):
        m=None
        for _ in range(30):
            m=move(c,g,rnd)
            if m: break
        if not m: break
        ax,sg,a,f,G,(c2,g2)=m; Q=Qv(c,g); Q2=Qv(c2,g2)
        if ax==1:
            phi=lambda y: sg*(a+f*(sg*y-a)) if sg==1 else None
            if sg==1: allowed=Q|{a+f*(y-a) for y in Q if y>a}
            else:     allowed=Q|{-(a+f*(-y-a)) for y in Q if -y>a}  # зеркально; уровни-границы
            # для sg=-1 граница y между клетками y-1,y; позиция в отражении: -y+1? проверяем шире:
            if sg==-1: allowed=Q|{-(a+f*((1-y)-a))+1 for y in Q if (1-y)>a}
        else:
            N=set()
            col=[p for p in c if p[0]*sg==a]
            for (x,y) in col:
                B=(x,y+1)
                if B in c and tuple(sorted(((x,y),B))) in g and (((x,y) in G)!=(B in G)): N.add(y+1)
            allowed=Q|N
            if len(N-Q)>len(Q)-1: rich+=1
        steps+=1
        if not Q2<=allowed:
            bad+=1; print('НАРУШЕНИЕ', ax,sg,a,f,sorted(Q),sorted(Q2-allowed)); 
        c,g=c2,g2
print('шагов',steps,'нарушений',bad,'шагов с «богатым» переломом',rich)
