# Candidate rewriting rules between actions, checked in the faithful model (P3+P5) on random reliefs with full seams.
import sys, random
sys.path.insert(0,'.')
from grid import do_stretch
random.seed(1)
def relief(h):
    C={(x,y) for x,hx in enumerate(h) for y in range(hx)}
    G=set()
    for (x,y) in C:
        for d in ((1,0),(0,1)):
            q=(x+d[0],y+d[1])
            if q in C: G.add(tuple(sorted(((x,y),q))))
    return C,G
def U(st,S,a,f):                         # stretch up, columns S, from level a
    if st is None: return None
    C,G=st; grp={p for p in C if p[0] in S and p[1]>=a}
    if not grp or min(p[1] for p in grp)!=a: return None
    return do_stretch(C,G,grp,1,1,f)
def Hz(st,a,f):                          # sideways: whole object from column a (tail of every row)
    if st is None: return None
    C,G=st; grp={p for p in C if p[0]>=a}
    return do_stretch(C,G,grp,0,1,f)
def same(p,q):
    if p is None or q is None: return p is None and q is None
    return p[0]==q[0]
rules={
 'R1 слить: U(S,a,f) затем U(S,a,g) = U(S,a,f*g)':
    lambda st,S,T,a,b,f,g: (U(U(st,S,a,f),S,a,g), U(st,S,a,f*g)),
 'R2 переставить: U(S,0,f), U(T,0,g)  (от земли)':
    lambda st,S,T,a,b,f,g: (U(U(st,S,0,f),T,0,g), U(U(st,T,0,g),S,0,f)),
 'R3 переставить: U(всё,a,f), U(всё,b,g)  (разные уровни)':
    lambda st,S,T,a,b,f,g: (U(U(st,ALL,a,f),ALL,b,g), U(U(st,ALL,b,g),ALL,a,f)),
 'R4 слить вбок: Hz(0,f) затем Hz(0,g) = Hz(0,f*g)':
    lambda st,S,T,a,b,f,g: (Hz(Hz(st,0,f),0,g), Hz(st,0,f*g)),
 'R5 вбок и вверх от земли переставить: Hz(0,f), U(всё,0,g)':
    lambda st,S,T,a,b,f,g: (U(Hz(st,0,f),ALL,0,g), Hz(U(st,ALL,0,g),0,f)),
}
for name,rule in rules.items():
    ok=bad=skip=0; ex=None
    for _ in range(400):
        h=[random.randint(1,5) for _ in range(random.randint(2,4))]
        st=relief(h); w=len(h); ALL=set(range(50)); globals()['ALL']=ALL
        S=set(random.sample(range(w),random.randint(1,w))); T=set(random.sample(range(w),random.randint(1,w)))
        a=random.randint(0,max(h)-1); b=random.randint(0,max(h)-1); f=random.randint(2,3); g=random.randint(2,3)
        p,q=rule(st,S,T,a,b,f,g)
        if p is None and q is None: skip+=1; continue
        if same(p,q): ok+=1
        else:
            bad+=1
            if ex is None: ex=(h,S,T,a,b,f,g,'левая' if p else 'левая запрещена','правая' if q else 'правая запрещена')
    print(f'{name}\n   совпало {ok}, не совпало {bad}, обе запрещены {skip}', ('пример: '+str(ex)) if ex else '')
