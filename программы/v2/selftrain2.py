exec(open('teacher2.py').read().split("if __name__=='__main__':")[0])
import time
levels=[(5,8,5,7),(5,10,5,8)]
for rnd,(w,hb,Lmin,Lmax) in enumerate(levels,2):
    W,Hb=w,hb
    before=test(1000+rnd,20,Lmin,Lmax)
    learned=0; imp=0; t0=time.time()
    for word,hs in problems(600+rnd,40,Lmin,Lmax):
        signal.alarm(60)
        try: r=learned_reduce(word)
        except TO: r=word
        finally: signal.alarm(0)
        if len(r)==lower(hs): continue
        signal.alarm(60)
        try: b=teacher2(hs,len(r))
        except TO: b=None
        finally: signal.alarm(0)
        if b and len(b)<len(r):
            imp+=1
            a,c=diff(r,b); lp=tuple(x[0] for x in a); sp=tuple(x[0] for x in c)
            if len(sp)<len(lp) and len(sp)<=3 and (lp,sp) not in rules: rules.append((lp,sp)); learned+=1
    after=test(1000+rnd,20,Lmin,Lmax)
    print(f'Круг {rnd}: коробка {w}×{hb}. Доказанно точно на новых задачах: до {before[0]}/{before[1]}, после {after[0]}/{after[1]}. Учитель улучшил {imp} из 40, новых правил {learned}, всего {len(rules)}. ({time.time()-t0:.0f} с)', flush=True)
