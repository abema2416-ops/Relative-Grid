# Self-training loop: the solver makes its own problems (growing difficulty), solves them with its rules,
# checks optimality by logic (lower bound), calls a time-limited brute-force "teacher" when it cannot prove
# optimality, and learns a new rule from every improvement the teacher finds. After each round it is tested
# on fresh problems it has never seen.
import time, signal, sys
exec(open('learn3.py').read().split("print('новых шаблонов")[0])
for (lp,sp),c in new.most_common():
    if len(sp)<len(lp) and len(sp)<=3 and (lp,sp) not in rules: rules.append((lp,sp))
from emeasure import E
class TO(Exception): pass
def _h(s,f): raise TO()
signal.signal(signal.SIGALRM,_h)
def lower(hs):
    return max(E(set(hs),6) or 0, (1 if len(hs)>1 else 0)+(1 if max(hs)>1 else 0))
def rand_act2(st):                                   # also makes sharp drops: partial sideways copies
    C,G=st; w=max(p[0] for p in C)+1; h=max(p[1] for p in C)+1
    r=random.random()
    if r<0.25: return ('H',random.randint(0,w-1),random.randint(2,3))
    if r<0.40 and h>1: return ('T',random.randint(0,w-1),random.randint(1,h-1),random.randint(2,3))
    S=frozenset(random.sample(range(w),random.randint(1,w)))
    return ('U',S,random.randint(0,h-1),random.randint(2,4))
def problems(seed,n,Lmin,Lmax):
    random.seed(seed); out=[]
    while len(out)<n:
        L_=random.randint(Lmin,Lmax); st=({(0,0)},set()); word=[]
        for _ in range(L_):
            for _ in range(40):
                a=rand_act2(st); r=apply(st,a)
                if r: word.append(a); st=r; break
        hs=heights(st[0])
        if hs and len(hs)>=3 and len(word)>=Lmin: out.append((word,hs))
    return out
def teach(word,hs,cur,secs):
    signal.alarm(secs)
    try:
        d,opt=bidir(hs,maxL=cur-1)
    except TO: d,opt=None,None
    finally: signal.alarm(0)
    return opt if d and d<cur else None
def test(seed,n,Lmin,Lmax,secs=60):
    proven=0; total=0
    for word,hs in problems(seed,n,Lmin,Lmax):
        signal.alarm(secs)
        try: r=learned_reduce(word)
        except TO: r=word
        finally: signal.alarm(0)
        total+=1; proven+= len(r)==lower(hs)
    return proven,total
levels=[(4,6,4,6),(5,8,5,7),(5,10,5,8)]
for rnd,(w,hb,Lmin,Lmax) in enumerate(levels,1):
    W,Hb=w,hb
    before=test(1000+rnd,20,Lmin,Lmax)
    learned=0; t0=time.time()
    for word,hs in problems(500+rnd,30,Lmin,Lmax):
        signal.alarm(60)
        try: r=learned_reduce(word)
        except TO: r=word
        finally: signal.alarm(0)
        if len(r)==lower(hs): continue
        opt=teach(word,hs,len(r),25)
        if opt:
            a,b=diff(r,opt); lp=tuple(x[0] for x in a); sp=tuple(x[0] for x in b)
            if len(sp)<len(lp) and len(sp)<=3 and (lp,sp) not in rules: rules.append((lp,sp)); learned+=1
    after=test(1000+rnd,20,Lmin,Lmax)
    print(f'Круг {rnd}: коробка {w}×{hb}, цепочки {Lmin}–{Lmax}. Доказанно точно на новых задачах: до {before[0]}/{before[1]}, после {after[0]}/{after[1]}. Новых правил: {learned}, всего {len(rules)}. ({time.time()-t0:.0f} с)', flush=True)
