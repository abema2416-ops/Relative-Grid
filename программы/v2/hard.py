# Hard cases: bigger box (5 x 10), longer chains (5-8 actions). No exact l is known here.
# Report: original length, local reducer, learned reducer, and a lower bound max(E(H), [w>=2]).
import time, sys
exec(open('learn3.py').read().split("print('новых шаблонов")[0])   # loads everything incl. 37 rules (round 2)
for (lp,sp),c in new.most_common():
    if len(sp)<len(lp) and len(sp)<=3 and (lp,sp) not in rules: rules.append((lp,sp))
from emeasure import E
W,Hb=5,10
random.seed(21); n=0; rows=[]
while n<25:
    L_=random.randint(5,8); st=({(0,0)},set()); word=[]
    for _ in range(L_):
        for _ in range(40):
            a=rand_act(st); r=apply(st,a)
            if r: word.append(a); st=r; break
    hs=heights(st[0])
    if hs is None or len(hs)<3 or len(word)<5: continue
    n+=1
    t0=time.time(); r1=reduce3(word); t1=time.time()-t0
    t0=time.time(); r2=learned_reduce(word); t2=time.time()-t0
    lb=max(E(set(hs),6) or 0, 1)
    rows.append((hs,len(word),len(r1),len(r2),lb))
    tag='ТОЧНО' if len(r2)==lb else f'коридор {lb}–{len(r2)}'
    print(f'{hs}: было {len(word)}, обычный {len(r1)} ({t1:.0f} с), с обучением {len(r2)} ({t2:.0f} с), нижняя оценка {lb} → {tag}', flush=True)
ex=sum(1 for r in rows if r[3]==r[4]); better=sum(1 for r in rows if r[3]<r[2])
print(f'ИТОГ: {len(rows)} фигур; обучение сократило сильнее обычного в {better}; ответ доказанно точный в {ex}')
